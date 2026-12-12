# Lore Forge interfaces

[The interface matrix](INTERFACES.md) maps the browser, API and CLI to the
same record and search implementations. The [browser](../web/index.html)
opens a bounded session through the owner launcher. It never needs an
operator token. [Programmatic clients](../hapa_lore_node/cli.py) keep bearer
authorization. Lore storage and [Overwind delivery](OVERWIND_CARD_PLANE.md)
remain separate.

| Capability | API | CLI | UI | Data source | Auth | Verification | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Health | GET /health | health | No health control | Service clock | Public | Offline HTTP test | Implemented |
| Metadata | GET /v1/capabilities | No command | No control | Runtime config | Bearer | Offline HTTP test | API only |
| Browser access | POST /ui/session | No command | Automatic on load | Process memory | Local origin and intent | HTTP and JS tests | Local launcher only |
| Record | POST /v1/lore | record | New lore via POST /ui/lore | Shared SQLite and Markdown writer | Bearer for API or UI session for browser | Temporary record and readback | Implemented |
| Search | GET /v1/lore/search | query | GET /ui/lore/search | SQLite projection | Bearer for API or UI session for browser | Temporary search | UI filters the latest 50 results in the selected view |
| Detail | GET /v1/lore/{entry_id} | No command | Opens a loaded result | SQLite or loaded entry | Bearer for API or UI session for search | Temporary API readback | UI has no direct ID lookup |

