# Tahadhari

A Django lesson site. Work in progress — see [EMPTY_DEPLOY.md](EMPTY_DEPLOY.md) for the local-to-Render Phase 0 guide and [checklist.md](checklist.md) for the full roadmap.

## Local dev

    test -f .env || cp .env.example .env
    uv sync
    uv run --env-file .env python manage.py check
    uv run --env-file .env python manage.py migrate
    uv run --env-file .env python manage.py runserver

## Tests

    uv run --env-file .env pytest -q
    uv run ruff check .
