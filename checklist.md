# Tahadhari TODO: from empty folder to live link

**Stack:** Django 6.1, Python 3.12+, uv, SQLite then PostgreSQL (switched in Phase 3, as the book does), Render + Neon.

Unmarked steps follow the book's blog sequence. **(+)** marks production steps added on top.

## Progress

- [ ] Phase 0: Repository and project setup
- [ ] Phase 1: Core lesson site (Chapter 1)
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
- [ ] `uv run python manage.py startapp lessons`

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

## Phase 1: Core lesson site (Chapter 1)

### Data model
- [ ] `Lesson` model with `title`, `slug`, `body`
- [ ] Add `publish`, `created`, `updated`
- [ ] Default ordering: newest first
- [ ] Database index on `publish`
- [ ] Activate the `lessons` app in `INSTALLED_APPS`
- [ ] `status` field with `TextChoices`: draft, review, published
- [ ] Many-to-one `author` link to the user model
- [ ] **(+)** `SourceReport` model (agency, reference, URL, occurrence date, aircraft type) and a `flight_phase` field
- [ ] `makemigrations`, inspect with `sqlmigrate`, then `migrate`

### Admin
- [ ] `createsuperuser`
- [ ] Register the models
- [ ] Set list columns, filters, search, slug prepopulation, date hierarchy
- [ ] Turn on facet counts for filters

### QuerySets and managers
- [ ] In `shell`: create, update, retrieve, filter, exclude, order, slice, count, delete
- [ ] Try a `Q` lookup and note when a QuerySet is evaluated
- [ ] Write the `published` custom manager

### Views, URLs, templates
- [ ] Function-based list and detail views
- [ ] `get_object_or_404` in the detail view
- [ ] `lessons/urls.py` with a namespace, included in `config/urls.py`
- [ ] `base.html`, list template, detail template
- [ ] Describe the request/response cycle for one page in the README
- [ ] **(+)** Tests: manager returns only published; draft detail gives 404

**Done when:** a lesson published in the admin appears on the site and a draft doesn't. Tag `v0.2`.

---

## Phase 2: Advanced features (Chapter 2)

### Canonical and SEO-friendly URLs
- [ ] Add `get_absolute_url()`
- [ ] Make `slug` unique for the publish date; migrate
- [ ] Change the URL pattern to `year/month/day/slug`
- [ ] Update the detail view, `get_absolute_url()` and template links

### Pagination
- [ ] Paginate the list view
- [ ] Reusable pagination template
- [ ] Handle non-numeric and out-of-range pages

### Class-based views
- [ ] Replace the list view with `ListView`
- [ ] Check pagination and error handling still work

### Share a lesson by email
- [ ] Form: your name, your email, recipient, note
- [ ] View that handles GET and POST
- [ ] Email credentials in environment variables
- [ ] Configure `MAILERS` (new in 6.1), console backend locally
- [ ] Send the email from the view
- [ ] Form template, URL, and a link on the detail page
- [ ] **(+)** Rate limit it, so strangers can't use your site to send spam

### Comments
- [ ] `Comment` model linked to `Lesson`, with an `active` flag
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
- [ ] Filter lessons by tag

### Related lessons
- [ ] Find lessons sharing tags, excluding the current one
- [ ] Order by shared tag count, then date; show four

### Template tags and filters
- [ ] Create the `templatetags` package
- [ ] Simple tag: total published lessons
- [ ] Inclusion tag: latest lessons
- [ ] Tag returning a QuerySet: most discussed
- [ ] Markdown filter
- [ ] **(+)** Sanitise the Markdown output; add reading time and flight-phase badge

### Sitemap and RSS
- [ ] Enable the sites and sitemaps apps
- [ ] `LessonSitemap` at `/sitemap.xml`; set the site domain in the admin
- [ ] RSS feed for latest lessons, linked from `base.html`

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

**Done when:** a misspelled search finds the lesson, and the sitemap and feed load. Tag `v0.4`.

---

## Phase 4: Hardening (Chapter 19)

The book also sets up uWSGI, NGINX and Daphne. Skip them here: Render handles the proxy and HTTPS, and Tahadhari has no WebSockets.

- [ ] Split settings into `base`, `local`, `production`
- [ ] Point `manage.py`, `wsgi.py`, pytest and CI at the right module
- [ ] SSL settings: redirect, proxy header, secure cookies, HSTS (start with a short duration), trusted origins
- [ ] `check --deploy` comes back clean
- [ ] A custom system check, e.g. fail if production uses the console mailer
- [ ] A small custom middleware, e.g. a request ID on each response
- [ ] A `seed_lessons` management command, safe to run twice
- [ ] **(+)** Content Security Policy middleware
- [ ] **(+)** A `publish_lesson` permission for editors
- [ ] **(+)** `FETCH_RAISE` on list pages in development to catch N+1 queries
- [ ] **(+)** Custom 404 and 500 pages, logging, error tracking

---

## Phase 5: Deploy and verify

- [ ] Set on Render: `DJANGO_SETTINGS_MODULE`, `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, email key, sender address
- [ ] Send mail through a provider's HTTPS API (free Render blocks SMTP ports)
- [ ] Verify your sender address or domain with that provider
- [ ] Merge to `main` and watch the build log
- [ ] From your machine, with the production `DATABASE_URL`: `createsuperuser`, then `seed_lessons`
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


