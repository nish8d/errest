# Elden Ring API

An ETL pipeline and REST API for Elden Ring game data. CSV sources are cleaned and
loaded into PostgreSQL, and a FastAPI service exposes full CRUD over 15 entity types
(weapons, armors, shields, ammos, items, ashes, bosses, locations, sorceries,
incantations, classes, creatures, npcs, spirits, talismans).

## Architecture

```
sq/
├── etl/        extract (read CSVs) → transform (clean, rename, parse nested JSON) → load (upsert)
├── db/         SQLAlchemy engine/session + SQL migration
├── models/     ORM tables + Pydantic request/response schemas
├── api/        FastAPI app + one router per entity
└── tests/      unit (transform, ETL loop) + integration (API) tests
```

- **ETL** parses Python-literal nested columns (attack stats, drops, etc.) into JSONB.
- **API** serves paginated list endpoints with per-entity filters, plus get/create/update/delete.
- **Data flow:** `python -m etl.run` seeds the DB; `uvicorn api.main:app` serves it.

## Setup

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# create databases: eldenring (main) and eldenring_test (tests)
psql -U postgres -d eldenring -f db/migrations/001_create_tables.sql
psql -U postgres -d eldenring_test -f db/migrations/001_create_tables.sql
cp .env.example .env   # then set DATABASE_URL
python -m etl.run      # seed the database
uvicorn api.main:app --reload
```

Tests:

```bash
# set TEST_DATABASE_URL if your test DB differs from the default
python -m pytest
```

## Design Decisions & Trade-offs

These are deliberate choices, with the reasoning and the trade-off accepted:

- **Explicit per-entity route files (no generic router factory).** The 15 routes are
  near-identical, so a factory would cut ~800 lines. They were kept explicit for
  readability — each route reads top-to-bottom with no indirection. Trade-off: a
  cross-cutting change (e.g. a new shared filter) must be applied in 15 places. The
  factory is the natural refactor if that repetition starts to bite.

- **`PUT` is a full replace; no `PATCH`.** `PUT` overwrites the whole record, so omitting
  an optional field resets it to null — standard REST replacement semantics. A separate
  `PATCH` for partial updates was intentionally not added to keep the surface small.

- **Stable pagination via `ORDER BY id`.** All list endpoints sort by primary key so
  paging never skips or duplicates rows. Trade-off: `id` is a random UUID, so the order
  is stable but not meaningful (not insertion- or name-ordered). A `sort` parameter or a
  `created_at` column would add meaningful ordering if needed.

- **Filter convention:** `name` is case-insensitive substring (`ilike`); all other text
  filters (`category`, `type`, `region`, `affinity`) are exact matches.

- **ETL isolates failures per entity.** A bad CSV fails only its own entity; the other 14
  still load, a summary is printed, and the process exits non-zero if any failed. Partial
  loads are more useful than aborting the whole run for an unreliable external source.

- **Numeric ETL columns use pandas nullable `Int64`.** Verified to load correctly against
  the current psycopg2; this path is driver-version-dependent and would be the first thing
  to check on a dependency bump.

- **Config is environment-driven.** `DATABASE_URL` (app) and `TEST_DATABASE_URL` (tests)
  come from the environment / `.env`; the DB engine is initialised lazily so importing the
  modules never requires a database. `.env` is gitignored.

- **`/health` returns 503 when the database is unreachable** so load balancers and
  orchestrators detect outages from the status code.

## Known Limitations (out of scope)

- No authentication / authorization.
- CORS defaults to `*`; lock down `ALLOWED_ORIGINS` before a production deployment with
  untrusted clients.
- ETL unit coverage focuses on the transform layer and the failure-isolation loop; the
  `upsert_dataframe` write path and several trivial `transform_*` functions are exercised
  through integration rather than dedicated unit tests.
