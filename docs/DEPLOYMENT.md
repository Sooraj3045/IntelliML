# Deployment

IntelliML ships as three containers: **db** (PostgreSQL 16), **backend** (Django + gunicorn) and
**frontend** (nginx serving the React build and proxying `/api`, `/admin` to the backend).

## 1. Single server with Docker Compose

Requirements: a Linux host with Docker Engine + the Compose plugin. Plan for ~4 GB RAM and
~6 GB disk for the image that includes PyTorch and TensorFlow (set `INSTALL_DL=false` to drop both).

```bash
git clone YOUR_REPOSITORY_URL && cd IntelliML
cp .env.example .env
python3 -c "import secrets; print(secrets.token_urlsafe(50))"   # paste as SECRET_KEY
# also set POSTGRES_PASSWORD and ALLOWED_HOSTS (your domain)
docker compose up -d --build
docker compose exec backend python manage.py createsuperuser    # optional, for /admin/
```

The app is on `http://SERVER:8080`. Migrations and `collectstatic` run automatically on start.

## 2. HTTPS

Terminate TLS in front of the frontend container, for example with Caddy on the host:

```
ml.example.com {
    reverse_proxy localhost:8080
}
```

Then in `.env`:

```
ALLOWED_HOSTS=ml.example.com
CSRF_TRUSTED_ORIGINS=https://ml.example.com
BEHIND_HTTPS_PROXY=True
```

and run `docker compose up -d`. `BEHIND_HTTPS_PROXY` turns on HTTPS redirects and secure cookies;
leave it off when testing over plain `http://localhost`.

## 3. Authentication warning

The API has **no authentication**. Before exposing it to the internet, restrict access
(Caddy `basicauth`, a VPN, or an SSO proxy), or add Django auth to the API first.

## 4. Operations

| Task | Command |
|---|---|
| Logs | `docker compose logs -f backend` |
| Update | `git pull && docker compose up -d --build` |
| Stop | `docker compose down` (add `-v` to **delete** data volumes) |
| DB backup | see [POSTGRESQL.md](POSTGRESQL.md) |

## 5. CI/CD

* `.github/workflows/ci.yml` runs on every push/PR: backend tests on PostgreSQL, PyTorch/TensorFlow tests,
  frontend tests + build, and Docker image builds.
* `.github/workflows/docker-publish.yml` pushes images to GitHub Container Registry when you push a `v*` tag.
  To deploy from those images, replace `build:` with `image: ghcr.io/<owner>/<repo>-backend:<tag>` (and `-frontend`) in `docker-compose.yml`.

## Tuning

* `WEB_CONCURRENCY` – gunicorn workers (each worker loads its own copy of the ML libraries; lower it on small servers).
* Training is synchronous with a 300 s limit. For long training jobs, add a task queue (see roadmap).
