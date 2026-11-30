# Hapa Lore Node Interface Contract

Local service at `http://127.0.0.1:8734`: public `/health`; bearer-protected `/v1/capabilities`, `POST /v1/lore`, and lore search/read routes. The browser Lore Forge UI is served by the node.

CLI: `python3 -m hapa_lore_node.cli health`, `record`, and `query`; it reads `HAPA_LORE_NODE_URL` and token configuration. Verify with compile and CLI help. `self_test` writes a real lore entry, so run it only intentionally.
