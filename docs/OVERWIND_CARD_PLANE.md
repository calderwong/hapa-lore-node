# Lore and the Overwind Card Plane

Lore owns Markdown and SQLite Bardic Record authoring. Its read-only origin adapter preserves native IDs, author, tags, references, metadata, and source time while appending immutable create, revise, and tombstone Card events. It does not invent comment or edge operations absent from the native source log.

After durable acknowledgement, Overwind Postgres is the subscriber truth for Card identity, history, and lineage. Redis serves hot heads and streams; Elasticsearch serves search, stable sort, and facets. Lore search remains authoritative for native Bardic Record text; cross-fleet Card retrieval uses Overwind and explicitly labels any bounded offline projection `local-stale`.

Overwind runs at `127.0.0.1:8788`. See `${HAPA_WORKSPACE_ROOT:-~/Desktop}/hapa/docs/UNIVERSAL_HAPA_CARD_PLANE.md`.
