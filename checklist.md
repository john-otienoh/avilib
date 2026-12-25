# AviLib roadmap: from project setup to a live aviation publication platform

**Stack:** Django 6.1, Python 3.12+, uv, SQLite then PostgreSQL (switched in Phase 3, as the book does), Render + Neon.

The product is a multi-publication aviation publishing and discovery platform. This rewrite is scoped through canonical article URLs; later phases remain roadmap items.

Unmarked steps follow the book's blog sequence. **(+)** marks production steps added on top.

## Progress

- [ ] Phase 0: Repository and project setup
- [ ] Phase 1: Core publishing platform (Chapter 1 adapted)
- [ ] Phase 2: URLs, pagination, sharing, comments (Chapter 2)
- [ ] Phase 3: Tags, feeds, search (Chapter 3)
- [ ] Phase 4: Hardening (Chapter 19)
- [ ] Phase 5: Deploy and verify
- [ ] Phase 6: Portfolio finish

---

## Phase 0: Repository and project setup

### Repository
- [ ] Create the `tahadhari` GitHub repo with a README, Python `.gitignore` and licence
- [ ] Clone it; work on one branch per phase

### Environment
- [ ] `uv init`, then `uv python pin 3.12`
- [ ] `uv add "django>=6.1.4,<6.2"`

### Project
- [ ] `uv run django-admin startproject config .`
- [ ] **(+)** `uv run python manage.py startapp accounts`, add `User(AbstractUser)`, set `AUTH_USER_MODEL` **before the first migrate**
- [ ] `uv run python manage.py migrate`
- [ ] `uv run python manage.py runserver` and open the welcome page
- [ ] Read through `settings.py`: `DEBUG`, `ALLOWED_HOSTS`, `INSTALLED_APPS`, `DATABASES`
- [ ] `uv run python manage.py startapp publishing`

### (+) Guardrails
- [ ] Read `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DATABASE_URL` from the environment; commit `.env.example`, never `.env`
- [ ] `uv add --dev pytest pytest-django ruff`; write one smoke test
- [ ] GitHub Actions runs ruff and pytest on every push

### (+) Empty deploy
- [ ] Add a `/healthz` view
- [ ] `uv add gunicorn whitenoise "psycopg[binary]" dj-database-url`
- [ ] Set `STATIC_ROOT` and the WhiteNoise middleware
- [ ] Create a Neon database and a Render web service
- [ ] Build: `pip install uv && uv sync --frozen && uv run python manage.py collectstatic --no-input && uv run python manage.py migrate`
- [ ] Start: `uv run gunicorn config.wsgi:application`

**Done when:** CI is green and the live `/healthz` returns 200. Tag `v0.1`.

---

## Phase 1: Core publishing platform (Chapter 1 adapted)

### Data model
- [x] `Publication` model with a name, slug, description and owner
- [x] `Article` model linked to a publication and author, with `title`, `slug`, `summary` and `body`
- [x] Article categories for news, analysis, features, interviews, opinion, research and industry commentary
- [x] Add `published_at`, `created_at`, `updated_at` and draft/review/published status
- [x] Default ordering: newest first
- [x] Database index on `published_at`
- [x] Activate the `publishing` app in `INSTALLED_APPS`
- [x] Article status field with `TextChoices`: draft, in review, published
- [x] **(+)** `AviationOccurrence` model with source agency/reference/URL, occurrence date, aircraft type and flight phase; link occurrences to articles
- [ ] `makemigrations`, inspect with `sqlmigrate`, then `migrate`

### Admin
- [ ] `createsuperuser`
- [x] Register publications, articles and aviation occurrences
- [x] Set editorial list columns, filters, search, slug prepopulation and date hierarchy
- [x] Turn on facet counts for filters

### QuerySets and managers
- [ ] In `shell`: create, update, retrieve, filter, exclude, order, slice, count, delete
- [ ] Try a `Q` lookup and note when a QuerySet is evaluated
- [x] Write the published-article custom manager

### Views, URLs, templates
- [x] Function-based article list and detail views
- [x] `get_object_or_404` in the detail view
- [x] `publishing/urls.py` with a namespace, included in `config/urls.py`
- [x] Shared base, article list and article detail templates
- [x] Describe the request/response cycle for one page in the README
- [ ] **(+)** Tests: published manager excludes drafts; draft detail gives 404

**Done when:** an article published in the admin appears on the site and a draft doesn't. Tag `v0.2`.

---

## Phase 2: Advanced features (Chapter 2)

### Canonical article URLs
- [x] Add `Article.get_absolute_url()`
- [x] Make an article slug unique for its publication date; migrate
- [x] Change the URL pattern to `articles/year/month/day/slug`
- [x] Resolve the detail view by publication date and slug
- [x] Update `get_absolute_url()`, article links and the canonical link element

### Pagination
- [ ] Paginate the list view
- [ ] Reusable pagination template
- [ ] Handle non-numeric and out-of-range pages

### Class-based views
- [ ] Replace the list view with `ListView`
- [ ] Check pagination and error handling still work

### Share an article by email
- [ ] Form: your name, your email, recipient, note
- [ ] View that handles GET and POST
- [ ] Email credentials in environment variables
- [ ] Configure `MAILERS` (new in 6.1), console backend locally
- [ ] Send the email from the view
- [ ] Form template, URL, and a link on the detail page
- [ ] **(+)** Rate limit it, so strangers can't use your site to send spam

### Comments
- [ ] `Comment` model linked to `Article`, with an `active` flag
- [ ] Register it in the admin
- [ ] `ModelForm` for comments
- [ ] View that handles the POST
- [ ] Comment form template
- [ ] Add comments and form to the detail view, then the template
- [ ] Simplify form rendering with Django's form templates
- [ ] **(+)** Use a template partial for the comment block
- [ ] **(+)** New comments start inactive; add a honeypot field

**Done when:** the share email prints in the console and a comment shows only after approval. Tag `v0.3`.

---

## Phase 3: Extending (Chapter 3)

### Tagging
- [ ] Add `django-taggit` (confirm 6.1 support), add `TaggableManager`, migrate
- [ ] Show tags on the list page
- [ ] Filter articles by tag

### Related articles
- [ ] Find articles sharing tags, excluding the current one
- [ ] Order by shared tag count, then date; show four

### Template tags and filters
- [ ] Create the `templatetags` package
- [ ] Simple tag: total published articles
- [ ] Inclusion tag: latest articles
- [ ] Tag returning a QuerySet: most discussed
- [ ] Markdown filter
- [ ] **(+)** Sanitise the Markdown output; add reading time and flight-phase badge

### Sitemap and RSS
- [ ] Enable the sites and sitemaps apps
- [ ] `ArticleSitemap` at `/sitemap.xml`; set the site domain in the admin
- [ ] RSS feed for latest articles, linked from `base.html`

### Move to PostgreSQL
- [ ] Run PostgreSQL locally with Docker
- [ ] `dumpdata` from SQLite, excluding `contenttypes` and `auth.permission`
- [ ] Point `DATABASES` at PostgreSQL; `migrate`
- [ ] `loaddata` (never commit the dump: it holds password hashes)

### Full-text search
- [ ] Add `django.contrib.postgres`
- [ ] Try the simple `__search` lookup
- [ ] Search several fields with `SearchVector`
- [ ] Search form, view, template, URL
- [ ] Stemming and ranking with `SearchQuery` and `SearchRank`
- [ ] Set the language configuration for stop words
- [ ] Weight title above body
- [ ] Trigram similarity (migration with `TrigramExtension`)
- [ ] **(+)** Fall back to trigram when full-text finds nothing
- [ ] **(+)** Stored search vector with a GIN index; compare `EXPLAIN ANALYZE`

**Done when:** a misspelled search finds an article, and the sitemap and feed load. Tag `v0.4`.

---

## Phase 4: Hardening (Chapter 19)

The book also sets up uWSGI, NGINX and Daphne. Skip them here: Render handles the proxy and HTTPS, and Tahadhari has no WebSockets.

- [ ] Split settings into `base`, `local`, `production`
- [ ] Point `manage.py`, `wsgi.py`, pytest and CI at the right module
- [ ] SSL settings: redirect, proxy header, secure cookies, HSTS (start with a short duration), trusted origins
- [ ] `check --deploy` comes back clean
- [ ] A custom system check, e.g. fail if production uses the console mailer
- [ ] A small custom middleware, e.g. a request ID on each response
- [ ] A `seed_articles` management command, safe to run twice
- [ ] **(+)** Content Security Policy middleware
- [ ] **(+)** A `publish_article` permission for editors
- [ ] **(+)** `FETCH_RAISE` on list pages in development to catch N+1 queries
- [ ] **(+)** Custom 404 and 500 pages, logging, error tracking

---

## Phase 5: Deploy and verify

- [ ] Set on Render: `DJANGO_SETTINGS_MODULE`, `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, email key, sender address
- [ ] Send mail through a provider's HTTPS API (free Render blocks SMTP ports)
- [ ] Verify your sender address or domain with that provider
- [ ] Merge to `main` and watch the build log
- [ ] From your machine, with the production `DATABASE_URL`: `createsuperuser`, then `seed_articles`
- [ ] Set the production site domain in the admin

### Smoke test on the live link
- [ ] List, detail, pagination, tag filter
- [ ] Draft URL gives 404
- [ ] Misspelled search works
- [ ] Share email reaches a real inbox
- [ ] Comment appears only after moderation
- [ ] `/sitemap.xml` and the feed show the live domain
- [ ] Back up the database and restore it once

---

## Phase 6: Portfolio finish

- [ ] README: live link, screenshots, architecture diagram, how to run
- [ ] README: what you did differently from the book, and why
- [ ] State on the site that it is not an official safety publication
- [ ] Tag `v1.0`
