# Hapa Lore Node Agent Guide

<!-- HAPA_ECOSYSTEM_AGENT_CONTEXT_START -->
## Ecosystem stage and claim discipline

- Treat this repository's Hapa-facing work as **First Pass / Prototype Stage** unless the owning docs explicitly declare a narrower, evidence-backed maturity for the capability in scope. Never imply a general stability, compatibility, availability, support, or production-readiness guarantee.
- `Core` means important to current ecosystem operation, not production-ready. Preserve explicit local states such as released, verified, MVP, scaffold, deprecated, or archive/reference, and keep each claim bounded to its evidence.
- Use Hapa as an artist kit: apps/nodes are work surfaces or specialized paints, Cards/Decks are reusable swatches and recipes, agents are paintbrushes, and protocols keep the canvas attributable and reversible. Begin from the nearest existing app, Card, agent pattern, or protocol as a jump-off point; inspect it, adapt it, verify it, and write useful evidence back.
- Preserve origin ownership, custody, authority, privacy, licenses, upstream attribution, and lineage. Hapa presence or integration never transfers upstream ownership.
- The open invite to for-profit and nonprofit teams is exploratory. Do not imply partnership, endorsement, acceptance, compatibility, decentralization, funding, nonprofit status, commerce capability, or commercial terms without separate evidence and explicit human approval.
- Canonical guidance: `$HAPA_FRONT_DOOR_ROOT/docs/ECOSYSTEM_STAGE_AND_PARTICIPATION.md` ([public copy](https://github.com/calderwong/hapa/blob/main/docs/ECOSYSTEM_STAGE_AND_PARTICIPATION.md)).
<!-- HAPA_ECOSYSTEM_AGENT_CONTEXT_END -->

Universal Hapa Card Plane v1 is released. Lore owns Markdown/SQLite Bardic Record authoring; acknowledged Card history and lineage live in Overwind Postgres. Preserve source references and do not fabricate unsupported native operations.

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
- Keep Lore Forge on the separate `/ui` session routes. Require launcher bind evidence, exact origin checks and browser intent. Never expose API tokens to the browser.
- Preserve the single typed pre-dispatch retry and text-only rendering in `web/lore*.js`. See [the interface contract](docs/INTERFACES.md).
- Do not commit `.node_token`, `.env`, generated SQLite databases, WAL/SHM sidecars, private lore drafts, or accidental local logs.
- Preserve YAML frontmatter, entry IDs, timestamps, authors, tags, and source links in lore Markdown.
- The live self-test creates a lore entry; run it only when that side effect is intended.
- Significant canon-affecting edits should link back to the Hapa wiki and/or Overwatch evidence.

## Hapa Connectivity

- Reads Markdown lore records, API writes, tags, and search queries.
- Produces Markdown entries, SQLite/FTS projections, timeline/search responses, and lore provenance.
- Related nodes: Hapa wiki, `hapa_second_brain`, `hapa-anvil-node`, `hapa-lance-node`, `hapa-quest-keeper`, and Overwatch operations.
- Canon source belongs in curated Markdown and wiki references; runtime DB projections belong in local data or vault snapshots.

## Completion Commit Protocol

- A source or documentation task is not complete until its intended changes are verified and recorded in a focused commit.
- Before committing, inspect the worktree and staged diff, then stage only the files intended for the task.
- Never commit credentials, runtime databases, logs, generated media, build outputs, private payloads, or workstation-specific absolute paths.
- Use a focused commit message, preserve the repository's configured identity, and never rewrite global Git identity settings.
- A commit does not authorize a push, merge, deployment, or other external action; those require the task's explicit authority.
- If required verification fails, the task is not complete: keep the failure visible and report the blocker.

## Verification

```bash
python -m compileall hapa_lore_node
python -m hapa_lore_node.cli --help
python -B -m unittest discover -s tests -p 'test_browser.py'
node --test tests/lore-session.test.cjs
```

Run `python -m hapa_lore_node.self_test` only when creating a real test lore entry is acceptable.


## New Application Build Gate

Whenever an agent picks up, resumes, or receives a handoff for a new application build task, it MUST complete this gate before implementation:

1. Re-read `$HAPA_FRONT_DOOR_ROOT/docs/HAPA_PROTOCOL_STANDARDS.md` on every pickup, resume, or handoff; a prior task review does not carry forward.
2. Confirm the intended app root and repository boundary. Every new standalone app MUST be initialized as its own Git repository before implementation files are created. If the app intentionally belongs in a monorepo, verify that the app path is tracked by that repository before implementation; do not create an accidental nested repository.
3. Inspect `git status --short --branch`, then establish or update the app README and `AGENTS.md` so Hapa standards remain visible inside the repository.
4. Record the standards review and verified repository root in the task, handoff, session note, or append-only board evidence.
