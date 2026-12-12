# Lore Forge interfaces

Use `python -m hapa_lore_node.cli` for the [CLI](../hapa_lore_node/cli.py). The [Forge UI](../web/index.html) accepts a token through Connect and retains it in browser local storage. Use a trusted local profile. Automatic first-party session setup remains a gap. The [service](../hapa_lore_node/app.py) stores local lore independently of [Overwind delivery](../docs/OVERWIND_CARD_PLANE.md).

| Capability | API | CLI | UI | Data source | Auth | Verification | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Connect | `GET /health`, `GET /v1/capabilities` | `health`, no dedicated capabilities command | Connect | Running node and capability list | Public health, bearer for capabilities | Confirm service health and protected access separately. | partial |
| Find entries | `GET /v1/lore/search` | `query` with `--type` and `--limit` | Timeline, Wisdom and Canon | Local SQLite projection | Bearer | Match filters and limits first. Compare a known fixture title and entry ID. | partial |
| Record an entry | `POST /v1/lore` | `record` with type, title and content | Record Lore | Markdown files and SQLite | Bearer plus write authority | In isolated storage, check one synthetic record against both its file and the query result. Check any downstream acknowledgement separately. | partial |
| Read one entry | `GET /v1/lore/{entry_id}` | No direct lookup command | Timeline lists search results | Local entry record | Bearer | Use an ID from search and compare its type, title and author with the detail response. | partial |
