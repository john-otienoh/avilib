# Tahadhari

A Django lesson site. Work in progress — see `docs/TODO.md`.

## Local dev

    cp .env.example .env
    uv sync
    uv run --env-file .env python manage.py migrate
    uv run --env-file .env python manage.py runserver

## Tests

    uv run pytest
    uv run ruff check .