# Hapa Lore Node

[Interface coverage and verification](docs/FEATURE_PARITY.md)

Hapa Lore Node is a local-first lore, canon, and memory service for the Hapa.ai ecosystem. It stores human-readable Markdown lore files and mirrors them into a SQLite-backed FastAPI API for search, retrieval, and new lore capture.

This repository is part of the local Hapa node workspace at `${HAPA_WORKSPACE_ROOT:-~/Desktop}/hapa-lore-node`. The global wiki page for this node is `[[Nodes/Existing/hapa-lore-node]]` in `${HAPA_WORKSPACE_ROOT:-~/Desktop}/Hapa_Worldbuilding_Wiki`.

## Verified repository facts

Original source review on 2026-05-21. Browser session contract revised on 2026-12-11.

- Runtime: Python FastAPI service in `hapa_lore_node/app.py`.
- CLI: HTTP client in `hapa_lore_node/cli.py`.
- Web UI: static HTML/JS at `web/index.html`, served by `GET /` when present.
- Data inputs: Markdown lore under `data/lore/daily/*.md` and `data/lore/entries/*.md` with YAML frontmatter.
- Data outputs: new lore entries are written back to Markdown under `data/lore/daily/` or `data/lore/entries/` and saved in SQLite.
- Database path default: `./data/lore/lore.db`.
- Default bind: `127.0.0.1:8734`.
- Auth: bearer token for `/v1/*` endpoints. Token priority is `HAPA_LORE_NODE_TOKEN`, then `.node_token`, then generated `.node_token` with mode `600`.
- Public endpoints: `GET /`, `GET /health`.
- Authenticated endpoints: `GET /v1/capabilities`, `POST /v1/lore`, `GET /v1/lore/search`, `GET /v1/lore/{entry_id}`.
- Dependencies listed in `requirements.txt`: FastAPI, Uvicorn, Pydantic, pydantic-settings, PyYAML, httpx, and python-multipart. SQLite support comes from Python's standard library.

## Inferred Hapa role

Hapa Lore Node is the Bardic Record: the node that turns Hapa's development history, agent reflections, pilot quotes, canon decisions, and wisdom nuggets into queryable memory. It should not be treated as the only source of truth for the wider ecosystem; it is a local service and archive that cross-links with Overwatch and the global Obsidian wiki.

Use it when a change, decision, or narrative pattern needs durable provenance rather than transient chat memory.

## Repository structure

```text
hapa_lore_node/
  app.py          FastAPI app, API routes, local Markdown ingestion
  auth.py         bearer-token loading/generation
  browser.py      first-party browser session checks and expiry
  cli.py          HTTP CLI for health, record, and query
  config.py       pydantic-settings defaults
  database.py     SQLite persistence and FTS/LIKE search
  models.py       Pydantic lore schemas
  self_test.py    live API smoke test harness
  __main__.py     uvicorn launcher
web/
  index.html      browser UI for timeline/search/recording
  lore.js         view controls and text-only lore rendering
  lore-session.js session establishment and bounded recovery
data/lore/
  daily/          daily progress Markdown records
  entries/        canon/reflection/wisdom Markdown records
  lore.db         generated SQLite database, ignored by git
```

## Install and run

From this repository:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m hapa_lore_node
```

The service defaults to `http://127.0.0.1:8734`. It intentionally forces loopback unless `HAPA_LORE_NODE_ALLOW_NON_LOOPBACK=true` is set.

## Lore Forge browser access

Open `http://127.0.0.1:8734/` after starting the owner launcher above. The
timeline opens automatically. A same-origin session lasts up to 30 minutes
and ends on process restart. Keep cookies enabled and use the literal
loopback address. No browser token entry is needed. The page removes the
obsolete local storage key without reading it. Clear that key separately
in any old browser profile or origin that never opens the updated UI.

The session permits archive search and recording. Its trust boundary is
the local machine. Other local software can make local HTTP requests.
Wildcard, remote, proxy and unknown listener configurations cannot establish
a browser session. API and CLI access continues to require a bearer for
`/v1/*`. See [the interface contract](docs/INTERFACES.md) for exact checks.

If a save is unconfirmed, check the timeline before submitting again.
The draft stays in the open page. Closing or refreshing the page loses
the unsaved draft. The UI never automatically retries ambiguous writes.

## CLI usage

The CLI talks to the running service. It reads `HAPA_LORE_NODE_URL` or defaults to `http://127.0.0.1:8734`; it reads auth from `HAPA_LORE_NODE_TOKEN` or `.node_token`.

```bash
# Public health check
python -m hapa_lore_node.cli health

# Record lore through the API
python -m hapa_lore_node.cli record \
  --type CANON_ENTRY \
  --title "New Architecture Decision" \
  --content "Decision body..." \
  --author "agent-or-human" \
  --tags "architecture,canon"

# Query lore through the API
python -m hapa_lore_node.cli query "authentication" --type CANON_ENTRY --limit 10
```

## API contract

Public:

- `GET /` — returns `web/index.html` if present.
- `GET /health` — returns status, service name, and timestamp.
- `GET /docs` and `GET /redoc` — local interface reference with a link to `/openapi.json`. Both use a static reader to avoid running third-party scripts on the UI origin.

Bearer-token protected:

- `GET /v1/capabilities` — service metadata and capability list.
- `POST /v1/lore` — create a lore entry and persist it to SQLite plus Markdown.
- `GET /v1/lore/search?q=<text>&type=<LoreType>&limit=<n>` — search lore.
- `GET /v1/lore/{entry_id}` — retrieve one lore entry.

Current lore types:

- `CANON_ENTRY`
- `AGENT_REFLECTION`
- `WISDOM_NUGGET`
- `DAILY_PROGRESS`
- `VOICE_OF_THE_PILOT`

## Data and provenance

Markdown files are the human-readable archive. SQLite is the query/runtime index. Treat generated secrets and runtime databases as local artifacts:

- Do not commit `.node_token`.
- Do not commit generated SQLite databases unless a task explicitly asks for a fixture.
- Keep private drafts, generated exports, and heavyweight media in `$HAPA_VAULT_ROOT` or a companion archive; represent them in this repo with placeholder paths, small Markdown records, or pointer manifests.
- Preserve third-party license notices from dependencies and copied assets.
- Link significant repo-level or ecosystem changes back to the global wiki page: `[[Nodes/Existing/hapa-lore-node]]`.

## Verification

Offline checks use the Python dependencies above and Node.js 18+ for the browser request tests. Only synthetic entries in temporary storage are written.

```bash
python -m compileall hapa_lore_node
python -m hapa_lore_node.cli --help
python -B -m unittest discover -s tests -p 'test_browser.py'
node --test tests/lore-session.test.cjs
```

Live API smoke test, when the service is running:

```bash
python -m hapa_lore_node.self_test
```

The self-test creates a real lore entry through the API, so run it only when that side effect is acceptable.

## Licensing and attribution

Project-level license: MIT under Hapa.ai / Calder Wong. See `LICENSE`.

Bananas attribution option: contributors may opt into Bananas work-contribution tracking for attribution. Bananas is an attribution/accounting layer, not an additional license restriction. Contributions remain under the project license unless a separate written agreement says otherwise.

## Support and related context

- Global wiki node page: `${HAPA_WORKSPACE_ROOT:-~/Desktop}/Hapa_Worldbuilding_Wiki/Nodes/Existing/hapa-lore-node.md`
- Overwatch node registry reference, when present: `${HAPA_WORKSPACE_ROOT:-~/Desktop}/.Overwatch/nodes/MAC_HAPA_LORE_NODE.md`
- Related Hapa concepts: `[[Canon/Living Canon Map]]`, `[[Systems/Phamiliars Field Guide]]`, `[[Operations/Overwatch Node Registry and Status Board]]`

<!-- HAPA-README-SCREENSHOT-2026-05-22 -->

## Screenshot

![hapa-lore-node UI screenshot](docs/assets/screenshots/readme-hapa-lore-node.png)

Hapa Lore Node chronicle timeline UI.


<!-- HAPA-README-QUALITY-PASS-2026-05-22 -->

## Hapa ecosystem context

<p>
  <img src="docs/assets/hapa-ecosystem-context/overview.jpg" alt="Hapa ecosystem context visual showing modular nodes, human and AI-agent interfaces, Hapa Cards, avatar-agents, Second Brain, and wiki enrichment loop" width="100%">
</p>

### Shared ecosystem pattern

Hapa is built as a constellation of modular nodes. Each node owns a focused capability, but participates in a shared protocol for provenance, handoff, cards, memory, and operations.

Every node is designed for both human operators and AI agents. The target contract is three surfaces: a UI for direct human review/control, an API for node-to-node and agent calls, and a CLI for scripted runs, audits, and handoffs. Individual repos may be at different maturity levels, but the public contract is that humans and agents can inspect, operate, and verify the node.

Hapa nodes power AI agents and avatar-agents that build new nodes and enhance existing ones. As work moves through the ecosystem, it is mined for utility, wisdom, and repeatable logic, then distilled into Hapa Cards: portable packets of skills, context, memories, and operational patterns.

Humans and AIs use Hapa Cards to discuss, ideate, prototype, and deploy increasingly complex workflows through a playable, card-collecting mechanic. Collaboration history, skills, work artifacts, and canonical decisions are stored in [hapa-second-brain](https://github.com/calderwong/hapa-second-brain), enriched into [Hapa Worldbuilding Wiki](https://github.com/calderwong/hapa-worldbuilding-wiki) entries, and converted back into cards. Avatar-agents can also be combined or specialized into purpose-built identities with their own storage, lore, canon, card decks, skills, and protocols.

### Purpose

Central chronicle for daily Hapa progress, lore entries, wisdom nuggets, and searchable canon/operator history.

### Current status

- Status: **active lore service**.
- Local source root: `${HAPA_WORKSPACE_ROOT:-~/Desktop}/hapa-lore-node`.
- This README is intended to be useful to both human operators and future agents: it should explain what the node is for, what it consumes, what it emits, how it connects to other Hapa nodes, and what should stay out of git.

### Inputs

- Lore logs, daily progress notes, wisdom entries, tags, and search queries

### Outputs

- SQLite/FTS lore archive, timeline views, canon/wisdom lists, and API responses

### Interfaces

- FastAPI backend
- SQLite FTS store
- Browser Lore Forge UI
- CLI

### Related Hapa nodes

- [Hapa AG / Dev Proto](https://github.com/calderwong/hapa-dev-proto-private) — Primary local-first app; many nodes feed it cards, assets, chat, debug, or projection data.
- [Hapa Worldbuilding Wiki](https://github.com/calderwong/hapa-worldbuilding-wiki) — Canonical Markdown graph for lore, nodes, names, cards, systems, and provenance.
- [Overwatch](https://github.com/calderwong/overwatch) — Operations map: inventory, source index, task inbox, protocols, and runbooks.
- [Hapa Telemetry Node](https://github.com/calderwong/hapa-telemetry-node) — Discovery/monitoring hub for node health, capabilities, launchers, and relationships.
- [Hapa Keys Node](https://github.com/calderwong/hapa-keys-node) — Local key vault used by authenticated nodes and tools.
- [Hapa Anvil Node](https://github.com/calderwong/hapa-anvil-node) — Card standardization/evaluation/forge node for turning raw card ideas into usable artifacts.
- [Hapa Janus World Node](https://github.com/calderwong/hapa-janus-world-node) — World-state truth kernel and event tape for Janus/desktop simulation work.
- [Hapa MLX Station](https://github.com/calderwong/hapa-mlx-station) — Apple Silicon media-generation station that produces visual/audio assets for cards, wiki, and production runs.
- [Hapa Lance Node](https://github.com/calderwong/hapa-lance-node) — Local indexing/projection layer for cards, wiki chunks, embeddings, and multimodal records.

### Operating contract

- Treat generated media, local databases, model weights, dependency folders, build outputs, app bundles, and secrets as runtime artifacts unless this README explicitly says otherwise.
- Prefer loopback/local operation first; expose network services only with explicit auth and operator intent.
- When this node produces artifacts for another node, record enough provenance for the receiving node or wiki page to recover the source path, command, prompt, or API request.
- Keep `README.md`, `LICENSE`, `NOTICE.md` where applicable, and repo-local screenshots current as the node evolves.

<!-- HAPA_NODE_ATLAS_DEMO:START -->
## See It In Action

<a href="https://calderwong.github.io/hapa-node-atlas/">
  <img src="https://calderwong.github.io/hapa-node-atlas/assets/atalas-hero-loop-poster.jpg" alt="Hapa Node Atlas live demo" width="360">
</a>

[Open the Hapa Node Atlas demo](https://calderwong.github.io/hapa-node-atlas/)
<!-- HAPA_NODE_ATLAS_DEMO:END -->

## Interface and Card Plane

- [Interface contract](docs/INTERFACES.md)
- [Overwind Card Plane](docs/OVERWIND_CARD_PLANE.md)
