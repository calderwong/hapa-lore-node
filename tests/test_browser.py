"""In-process HTTP only. Never open a socket or ingest the operator's archive."""
import os
import secrets
import tempfile
import unittest
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import httpx

from hapa_lore_node import browser, config

BIND = ("127.0.0.1", 8734)
ORIGIN = "http://127.0.0.1:8734"
INTENT = {"Origin": ORIGIN, "Sec-Fetch-Site": "same-origin", "X-Hapa-UI-Intent": "lore-forge"}
DRAFT = {"type": "WISDOM_NUGGET", "author": "test", "title": "Test entry", "content": "Synthetic"}


class TestBrowser(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        (cls.root / "entries").mkdir()
        settings = config.Settings(HAPA_LORE_NODE_DB_PATH=cls.root / "test.db",
                                   HAPA_LORE_NODE_DATA_DIR=cls.root,
                                   HAPA_LORE_NODE_TOKEN_FILE=cls.root / ".unused")
        cls.token = secrets.token_urlsafe()
        with patch.dict(os.environ, {"HAPA_LORE_NODE_TOKEN": cls.token}), \
                patch.object(config, "load_settings", return_value=settings):
            from hapa_lore_node import app as owner
        assert owner.db.db_path == settings.HAPA_LORE_NODE_DB_PATH
        cls.owner = owner
        cls.app = owner.app
        owner.db.initialize()

    async def asyncSetUp(self):
        self.app.state.lore_ui_bind = BIND
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app), base_url=ORIGIN)
        self.addAsyncCleanup(self.client.aclose)

    async def start(self):
        response = await self.client.post("/ui/session", headers=INTENT)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        self.assertEqual(response.headers["cache-control"], "no-store")
        return response

    async def test_launcher_records_bound_listener(self):
        from hapa_lore_node import __main__ as launcher
        with patch.dict(os.environ, {"HAPA_LORE_NODE_HOST": "127.0.0.1",
                                    "HAPA_LORE_NODE_PORT": "8812"}), \
                patch.object(launcher.uvicorn, "run") as run:
            launcher.main()
        run.assert_called_once_with(self.app, host=BIND[0], port=8812,
                                    reload=False, proxy_headers=False)
        self.assertEqual(self.app.state.lore_ui_bind, (BIND[0], 8812))

    async def test_bound_session_and_no_readable_authority(self):
        issued = await self.start()
        cookie = issued.headers["set-cookie"].lower()
        for flag in ["httponly", "samesite=strict", "path=/ui", "max-age=1800"]:
            self.assertIn(flag, cookie)
        self.assertNotIn("domain=", cookie)
        self.assertNotIn("access-control-allow-origin", issued.headers)
        self.assertNotIn("set-cookie", (await self.start()).headers)
        sid = self.client.cookies[browser.COOKIE]
        for path in ["/", "/lore-session.js", "/lore.js", "/health", "/docs", "/redoc", "/openapi.json"]:
            result = await self.client.get(path)
            self.assertEqual(result.status_code, 200)
            self.assertFalse(self.token in result.text or sid in result.text)
            self.assertNotIn("https://cdn.", result.text)
            if path == "/":
                script = result.text.split("script data-hapa-kanban-ingress=")[1].split(">", 1)[1].split("</script>")[0]
                digest = b64encode(sha256(script.encode()).digest()).decode()
                self.assertIn("sha256-" + digest, result.headers["content-security-policy"])
            if path.endswith(".js"):
                for forbidden in ("Authorization", "Bearer ", "prompt(", "document.cookie",
                                  "localStorage.get", "localStorage.set", "innerHTML"):
                    self.assertNotIn(forbidden, result.text)

    async def test_reject_cross_origin_missing_headers_and_body(self):
        await self.start()
        for key, wrong in [("Host", "localhost:8734"), ("Host", "127.0.0.1:9000"),
                           ("Origin", "http://127.0.0.1:9000"), ("Origin", "null"),
                           ("Sec-Fetch-Site", "same-site"), ("X-Hapa-UI-Intent", "other")]:
            for path in ["/ui/session", "/ui/lore"]:
                for mutation in ("missing", "wrong", "duplicate"):
                    request = self.client.build_request("POST", path, headers=INTENT,
                                                        json=DRAFT if path == "/ui/lore" else None)
                    if mutation == "missing":
                        del request.headers[key]
                    elif mutation == "wrong":
                        request.headers[key] = wrong
                    else:
                        request.headers = httpx.Headers(request.headers.multi_items() + [(key, wrong)])
                    response = await self.client.send(request)
                    self.assertEqual(response.status_code, 403, (key, path, mutation))
                    self.assertNotIn("set-cookie", response.headers)
        for kwargs in ({"content": b"{}"}, {"params": {"input": "unexpected"}}):
            response = await self.client.post("/ui/session", headers=INTENT, **kwargs)
            self.assertEqual(response.status_code, 400)
        forwarded = await self.client.post("/ui/session", headers={**INTENT, "X-Forwarded-For": "127.0.0.1"})
        self.assertEqual(forwarded.status_code, 403)

    async def test_untrusted_peer_bind_and_port(self):
        for bind in [None, ("0.0.0.0", 8734), ("::", 8734), ("192.0.2.1", 8734),
                     ("localhost", 8734), ("127.0.0.1", 9123)]:
            self.app.state.lore_ui_bind = bind
            response = await self.client.post("/ui/session", headers=INTENT)
            self.assertEqual(response.status_code, 403, bind)
        self.app.state.lore_ui_bind = BIND
        transport = httpx.ASGITransport(app=self.app, client=("192.0.2.1", 1000))
        async with httpx.AsyncClient(transport=transport, base_url=ORIGIN) as remote:
            self.assertEqual((await remote.post("/ui/session", headers=INTENT)).status_code, 403)

    async def test_expiry_rejects_before_write_and_bearer_stays_separate(self):
        await self.start()
        bearer = {"Authorization": "Bearer " + self.token}
        with patch.object(self.owner.db, "save_entry", wraps=self.owner.db.save_entry) as save:
            for path in ["/v1/capabilities", "/v1/lore/search", "/v1/lore/test"]:
                self.assertIn((await self.client.get(path, headers=INTENT)).status_code, (401, 403))
            self.assertIn((await self.client.post("/v1/lore", json=DRAFT)).status_code, (401, 403))
            self.assertEqual((await self.client.get("/v1/capabilities", headers=bearer)).status_code, 200)
            with patch.object(browser, "monotonic", return_value=browser.monotonic() + browser.TTL_SECONDS + 1):
                denied = await self.client.post("/ui/lore", headers={**INTENT, **bearer}, json=DRAFT)
                self.assertEqual(denied.status_code, 401)
                self.assertEqual(denied.json()["detail"], {"code": "lore_session_required", "phase": "pre_dispatch"})
                save.assert_not_called()
                await self.start()
            created = await self.client.post("/ui/lore", json=DRAFT, headers=INTENT)
            self.assertEqual(created.status_code, 200)
            save.assert_called_once()
            entry = created.json()
            self.assertTrue((self.root / "entries" / (entry["id"] + ".md")).is_file())
            read_headers = {key: value for key, value in INTENT.items() if key != "Origin"}
            result = await self.client.get("/ui/lore/search", headers=read_headers)
            self.assertEqual(result.json(), [entry])
            self.assertEqual(result.headers["cache-control"], "no-store")
            api = await self.client.get("/v1/lore/" + entry["id"], headers=bearer)
            self.assertEqual(api.json(), entry)
            bad = await self.client.get("/ui/lore/search", headers={**INTENT, "Origin": "null"})
            self.assertEqual(bad.status_code, 403)
