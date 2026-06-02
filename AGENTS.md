# Hapa Lore Node Agent Guide

## Node Role

`hapa-lore-node` is the local Bardic Record for Hapa lore, canon, daily progress, agent reflections, and searchable operator memory. Markdown files remain the human-readable archive; SQLite is the local query projection.

## Source Of Truth

- `README.md` defines the node role, API, CLI, storage, and verification commands.
- `hapa_lore_node/` owns the FastAPI service, CLI, auth, config, database, models, and self-test.
- `data/lore/daily/` and `data/lore/entries/` hold Markdown lore records.
- `web/index.html` is the browser Lore Forge UI.
- `SECURITY.md` defines publication secret checks.

## Safe Edit Boundaries

- Keep the service loopback-first and bearer-token gated for `/v1/*`.
- Do not commit `.node_token`, `.env`, generated SQLite databases, WAL/SHM sidecars, private lore drafts, or accidental local logs.
- Preserve YAML frontmatter, entry IDs, timestamps, authors, tags, and source links in lore Markdown.
- The live self-test creates a lore entry; run it only when that side effect is intended.
- Significant canon-affecting edits should link back to the Hapa wiki and/or Overwatch evidence.

## Hapa Connectivity

- Reads Markdown lore records, API writes, tags, and search queries.
- Produces Markdown entries, SQLite/FTS projections, timeline/search responses, and lore provenance.
- Related nodes: Hapa wiki, `hapa_second_brain`, `hapa-anvil-node`, `hapa-lance-node`, `hapa-quest-keeper`, and Overwatch operations.
- Canon source belongs in curated Markdown and wiki references; runtime DB projections belong in local data or vault snapshots.

## Verification

```bash
python -m compileall hapa_lore_node
python -m hapa_lore_node.cli --help
```

Run `python -m hapa_lore_node.self_test` only when creating a real test lore entry is acceptable.
