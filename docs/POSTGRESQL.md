# PostgreSQL

The PostgreSQL driver (`psycopg[binary]`) is part of `backend/requirements.txt`.

## With Docker (recommended)

`docker compose up --build` starts PostgreSQL 16 with a persistent `pgdata` volume and
configures the backend automatically.

## Without Docker

1. Install PostgreSQL and create a database: `createdb intelliml`
2. In `backend`, copy `.env.example` to `.env` and set:

```
DB_ENGINE=postgres
DB_NAME=intelliml
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
```

3. Run `python manage.py migrate`.

Switch back to SQLite at any time by setting `DB_ENGINE=sqlite`. Data is not migrated between the two.

Do not commit `.env` or real database credentials.

## Backups (Docker)

```bash
docker compose exec db pg_dump -U intelliml intelliml > backup.sql
docker compose exec -T db psql -U intelliml intelliml < backup.sql   # restore
```

Uploaded CSV files live in the `media` volume and need to be backed up separately.
