# CAMPFIRE — Hapa Lore Node

## Take

- This node is a local Bardic Record for Hapa: Markdown lore plus a FastAPI/SQLite query surface.
- Verified runtime surface: `python -m hapa_lore_node` serves FastAPI on loopback `127.0.0.1:8734` by default.
- Verified API surface: public `/` and `/health`; bearer-protected `/v1/capabilities`, `/v1/lore`, `/v1/lore/search`, `/v1/lore/{entry_id}`.
- Verified archive surface: `data/lore/daily` and `data/lore/entries` contain YAML-frontmatter Markdown lore records.
- Verified UI surface: `web/index.html` is a static browser interface for timeline/search/recording.

## Reject

- Do not overclaim production status. This is a working local scaffold unless a current live smoke test proves otherwise.
- Do not treat generated files as canon by default: `.node_token`, `.venv`, `__pycache__`, and `data/lore/lore.db` are local runtime artifacts.
- Do not remove third-party notices from dependencies or copied assets.
- Do not publish bearer tokens or local secrets into wiki pages, commits, or handoffs.

## Add

- Project-level license is MIT under Hapa.ai / Calder Wong.
- Bananas attribution option: contributors may opt into Bananas work-contribution tracking for attribution; this is not an extra license restriction.
- Global wiki anchor: `[[Nodes/Existing/hapa-lore-node]]`.
- Provenance path: `${HAPA_WORKSPACE_ROOT:-~/Desktop}/hapa-lore-node`.

## Route

- Route lore/canon summaries to `[[Canon/Living Canon Map]]` when they become world-level truth.
- Route node-operational changes to `[[Operations/Overwatch Node Registry and Status Board]]` when they affect workspace navigation.
- Route capability updates to `[[Capabilities/Index]]` and the node-specific capability profiles when this API grows.
- Route emotional/narrative companion implications to Love; route falsifiable runtime claims to Truth; route priority/action decisions to Conviction.

## Residue

Hapa Lore Node is the memory temple with a service door. The Markdown archive is legible to humans and agents; the API turns that archive into usable runtime context. Keep those two surfaces synchronized, keep provenance explicit, and keep secrets out of the fire.
