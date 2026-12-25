# AviLib: local project to live deployment

This guide covers the local-to-Render setup. The Django project package is `config`, and the aviation publishing app is `publishing`.

## 1. Run locally with SQLite first

Use Python 3.12 and the repository's `uv.lock`:

```sh
uv python pin 3.12
uv sync --frozen
```

Create `.env` from `.env.example` if it does not already exist. Keep `.env` local; `.gitignore` excludes it. The template uses a development-only key and leaves `DATABASE_URL` unset, so the project uses SQLite locally.

```sh
test -f .env || cp .env.example .env
uv run --env-file .env python manage.py check
uv run --env-file .env python manage.py migrate
uv run --env-file .env python manage.py runserver
```

Open `http://127.0.0.1:8000/healthz`, or request it with:

```sh
curl -i http://127.0.0.1:8000/healthz
```

It should return HTTP 200 and `{"status": "ok"}`. Then run the project checks:

```sh
uv run --env-file .env pytest -q
uv run ruff check .
```

The custom user model must exist before the first migration:

```python
# accounts/models.py
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    pass
```

`AUTH_USER_MODEL = "accounts.User"` is set in `config/settings.py`. The initial `accounts` migration is already present.

## 2. Settings used in both environments

The relevant settings in `config/settings.py` are:

```python
SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = os.environ.get("DEBUG", "False").lower() == "true"
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("ALLOWED_HOSTS", "").split(",")
    if host.strip()
]

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
        conn_health_checks=True,
    )
}
# Needed for Neon’s transaction-pooled connection endpoint.
DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
```

`whitenoise.middleware.WhiteNoiseMiddleware` sits immediately after Django's `SecurityMiddleware`. Production static files use `whitenoise.storage.CompressedManifestStaticFilesStorage`; local development uses Django's normal static file storage. The proxy SSL header lets canonical URLs retain the public HTTPS scheme after Render terminates TLS.

The health check is deliberately independent of the database:

```python
# config/views.py
from django.http import JsonResponse


def healthz(request):
    return JsonResponse({"status": "ok"})
```

```python
# config/urls.py
from django.contrib import admin
from django.urls import path

from config.views import healthz

urlpatterns = [
    path("admin/", admin.site.urls),
    path("healthz", healthz, name="healthz"),
]
```

## 3. Prepare Neon and Render

1. In Neon, copy the **pooled** PostgreSQL connection string. Keep its TLS parameters (`sslmode=require` and `channel_binding=require`) and use a current database credential.
2. In Render, create a Python web service for this repository and its deployment branch. Keep the service root at the repository root so Render finds `pyproject.toml`, `uv.lock`, and `.python-version`.
3. Add these environment variables in the Render service dashboard:

   | Name | Value |
   | --- | --- |
   | `SECRET_KEY` | Generate a fresh secret in Render. |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | The service host, for example `avilib.onrender.com`. |
   | `DATABASE_URL` | The full Neon pooled URL; enter it as a secret and do not commit it. |

   The URL has this general form; use the actual value from Neon only in Render:

   ```text
   postgresql://<user>:<new-password>@<pooled-host>/<database>?sslmode=require&channel_binding=require
   ```

The repository's `.python-version` should be tracked and contain `3.12`, matching the local pin. Render reads this file to select Python; alternatively set Render's `PYTHON_VERSION` to a full Python 3.12 patch version.

## 4. Render commands and health check

`render.yaml` runs `build.sh` during build and `migrate.sh` before deploy. Their commands are:

**Build command**

```sh
pip install uv
uv sync --no-dev
uv run python manage.py collectstatic --noinput
```

**Pre-deploy command**

```sh
pip install uv
uv sync --no-dev
uv run python manage.py migrate
```

**Start command**

```sh
uv run gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-10000}
```

Set the Render health check path to `/healthz`. Render provides `DATABASE_URL` to the pre-deploy command, which applies the publishing schema and imports any legacy lesson records.

Push the changes, wait for CI and the Render deploy to finish, then open `https://<service-host>/healthz`. Phase 0 is complete when CI is green and the live endpoint returns HTTP 200. Tag the commit `v0.1`.

## Code corrections captured here

- Django and Gunicorn use the `config.*` project package.
- Published content is managed by the `publishing` app. Its first data migration imports existing articles and aviation records from the legacy `lessons_*` tables.
- Django is constrained to `>=6.1.4,<6.2`.
- WhiteNoise middleware and production static storage are configured.
- Neon transaction pooling disables server-side cursors.
- Local pytest must use `--env-file .env` so Django sees the local settings before pytest-django initializes.
- `.python-version` is allowed through `.gitignore` so the Python 3.12 pin can be committed.

References: [Render Django deploy guide](https://render.com/docs/deploy-django), [Render Python version](https://render.com/docs/python-version), and [Django transaction pooling and server-side cursors](https://docs.djangoproject.com/en/6.1/ref/databases/#transaction-pooling-and-server-side-cursors).
