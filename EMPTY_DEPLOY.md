# Tahadhari: local project to empty deploy

This guide stops at the Phase 0 empty deploy. It describes the project as it is named in this repository: the Django project package is `avilib`, so Django and Gunicorn paths use `avilib.*` (the earlier checklist's `config.*` paths do not match this checkout).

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

`AUTH_USER_MODEL = "accounts.User"` is set in `avilib/settings.py`. The initial `accounts` migration is already present.

## 2. Settings used in both environments

The relevant settings in `avilib/settings.py` are:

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
```

`whitenoise.middleware.WhiteNoiseMiddleware` sits immediately after Django's `SecurityMiddleware`. Production static files use `whitenoise.storage.CompressedManifestStaticFilesStorage`; local development uses Django's normal static file storage.

The health check is deliberately independent of the database:

```python
# avilib/views.py
from django.http import JsonResponse


def healthz(request):
    return JsonResponse({"status": "ok"})
```

```python
# avilib/urls.py
from django.contrib import admin
from django.urls import path

from avilib.views import healthz

urlpatterns = [
    path("admin/", admin.site.urls),
    path("healthz", healthz, name="healthz"),
]
```

## 3. Prepare Neon and Render

1. In Neon, copy the **pooled** PostgreSQL connection string. Keep its TLS parameters (`sslmode=require` and `channel_binding=require`) and use the new password created after rotating the credential pasted into chat.
2. In Render, create a Python web service for this repository and its deployment branch. Keep the service root at the repository root so Render finds `pyproject.toml`, `uv.lock`, and `.python-version`.
3. Add these environment variables in the Render service dashboard:

   | Name | Value |
   | --- | --- |
   | `SECRET_KEY` | Generate a fresh secret in Render. |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | The service host, for example `tahadhari.onrender.com`. |
   | `DATABASE_URL` | The full Neon pooled URL; enter it as a secret and do not commit it. |

   The URL has this general form; use the actual value from Neon only in Render:

   ```text
   postgresql://<user>:<new-password>@<pooled-host>/<database>?sslmode=require&channel_binding=require
   ```

The repository's `.python-version` should be tracked and contain `3.12`, matching the local pin. Render reads this file to select Python; alternatively set Render's `PYTHON_VERSION` to a full Python 3.12 patch version.

## 4. Render commands and health check

Use these service commands:

**Build command**

```sh
uv sync --frozen --no-dev && uv run --no-sync python manage.py collectstatic --no-input && uv run --no-sync python manage.py migrate --noinput
```

**Start command**

```sh
uv run --no-sync gunicorn avilib.wsgi:application --bind 0.0.0.0:${PORT:-10000}
```

Set the Render health check path to `/healthz`. Render has native `uv` support when `uv.lock` is in the repository root, so the build does not need a separate `pip install uv` step. The build's `migrate` command uses the Neon database because Render provides `DATABASE_URL` to the build environment.

Push the changes, wait for CI and the Render deploy to finish, then open `https://<service-host>/healthz`. Phase 0 is complete when CI is green and the live endpoint returns HTTP 200. Tag the commit `v0.1`.

## Code corrections captured here

- The generated project is `avilib`, not `config`; Render's WSGI target is `avilib.wsgi:application`.
- Django is constrained to `>=6.1.4,<6.2`.
- WhiteNoise middleware and production static storage are configured.
- Neon transaction pooling disables server-side cursors.
- Local pytest must use `--env-file .env` so Django sees the local settings before pytest-django initializes.
- `.python-version` is allowed through `.gitignore` so the Python 3.12 pin can be committed.

References: [Render Django deploy guide](https://render.com/docs/deploy-django), [Render Python version](https://render.com/docs/python-version), and [Django transaction pooling and server-side cursors](https://docs.djangoproject.com/en/6.1/ref/databases/#transaction-pooling-and-server-side-cursors).
