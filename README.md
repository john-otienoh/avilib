# AviLib

AviLib is a digital publishing and discovery platform for aviation news, analysis, features, interviews, opinion, research and industry commentary. It is being built as a multi-publication editorial platform, with aviation-specific records linked to published articles.

The backend currently supports publications, editorial article states and categories, aviation occurrence data, public article discovery, and canonical dated article URLs. The roadmap is in [checklist.md](checklist.md); deployment setup is documented in [EMPTY_DEPLOY.md](EMPTY_DEPLOY.md).

## Local dev

    test -f .env || cp .env.example .env
    uv sync
    uv run --env-file .env python manage.py check
    uv run --env-file .env python manage.py migrate
    uv run --env-file .env python manage.py runserver

The public article index is at `/articles/`. Published article URLs use `/articles/year/month/day/slug/`.

The request enters through `config.urls`; the `articles/` route sends it to `publishing.urls` and the article view. The view queries published articles and renders the matching publishing template. A detail request is resolved by publication date and slug, and the response includes the article's canonical URL.

## Tests

    uv run --env-file .env pytest -q
    uv run ruff check .
