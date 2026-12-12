# Hapa Lore Node interface contract

Use `python -m hapa_lore_node` at the owner root. The default origin is
`http://127.0.0.1:8734`. CLI commands below follow
`python -m hapa_lore_node.cli`. See [README](../README.md) for setup.

| Capability | API | CLI | UI | Data source | Auth | Verification | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Health | GET /health | health | No health control | Service clock | Public | Offline HTTP test | Implemented |
| Metadata | GET /v1/capabilities | No command | No control | Runtime config | Bearer | Offline HTTP test | API only |
| Browser access | POST /ui/session | No command | Automatic on load | Process memory | Local origin and intent | HTTP and JS tests | Local launcher only |
| Record | POST /v1/lore | record | New lore via POST /ui/lore | Shared SQLite and Markdown writer | Bearer for API or UI session for browser | Temporary record and readback | Implemented |
| Search | GET /v1/lore/search | query | GET /ui/lore/search | SQLite projection | Bearer for API or UI session for browser | Temporary search | UI filters the latest 50 results in the selected view |
| Detail | GET /v1/lore/{entry_id} | No command | Opens a loaded result | SQLite or loaded entry | Bearer for API or UI session for search | Temporary API readback | UI has no direct ID lookup |

## Browser contract

The launcher records the actual listener and disables proxy header trust.
Only a literal loopback listener with matching socket address, loopback peer,
exact Host, `Sec-Fetch-Site: same-origin` and `X-Hapa-UI-Intent: lore-forge`
qualifies. All POSTs require the exact Origin including the nondefault port.
A same-origin GET may omit Origin. A supplied Origin must match. Forwarded
requests fail closed. The browser session routes do not enable CORS.

Send an empty POST without a query to establish or resume the session.
A 204 reply has no body. The opaque host-only cookie is HttpOnly, SameSite
Strict and scoped to /ui. Sessions expire 30 minutes after issue, on process
restart or on eviction from the 64-session table. Resuming does not extend
the deadline. The session cannot authorize bearer routes.

Only a 401 with detail code `lore_session_required` and phase `pre_dispatch`
authorizes one automatic renewal and one replay. Concurrent requests share
the renewal. A second rejection, transport failure, malformed response or
server error stops recovery. Check the timeline before resubmitting any
unconfirmed save. The UI keeps unsaved content in the open page only.

## Evidence boundaries

The offline tests cover the launcher call, in-process HTTP behavior and
browser request logic. They do not establish live deployment or visual
acceptance. The live self-test creates an actual archive entry. Only run
it when that write is intended.
