from django.core.management.color import no_style
from django.db import migrations
from django.utils import dateparse, timezone


def _read_legacy_rows(connection, table_name, columns):
    quote_name = connection.ops.quote_name
    selected_columns = ", ".join(quote_name(column) for column in columns)
    query = f"SELECT {selected_columns} FROM {quote_name(table_name)} ORDER BY {quote_name('id')}"

    with connection.cursor() as cursor:
        cursor.execute(query)
        return cursor.fetchall()


def _as_aware_datetime(value):
    if isinstance(value, str):
        value = dateparse.parse_datetime(value)
    if timezone.is_naive(value):
        value = timezone.make_aware(value, timezone.get_default_timezone())
    return value


def import_legacy_lesson_records(apps, schema_editor):
    connection = schema_editor.connection
    database = connection.alias
    tables = set(connection.introspection.table_names())
    old_post_table = "lessons_post"
    old_source_table = "lessons_sourcereport"
    article_rows = []

    if old_post_table in tables:
        article_rows = _read_legacy_rows(
            connection,
            old_post_table,
            ("id", "title", "slug", "body", "publish", "created", "updated", "status", "author_id"),
        )

    Article = apps.get_model("publishing", "Article")
    AviationOccurrence = apps.get_model("publishing", "AviationOccurrence")
    Publication = apps.get_model("publishing", "Publication")
    publication = None

    if article_rows:
        first_article = article_rows[0]
        publication = Publication.objects.using(database).create(
            name="AviLib",
            slug="avi-lib",
            description="The original AviLib publication.",
            owner_id=first_article[8],
        )
        status_values = {"DF": "draft", "RW": "review", "PB": "published"}

        for row in article_rows:
            article = Article.objects.using(database).create(
                pk=row[0],
                publication_id=publication.pk,
                title=row[1],
                slug=row[2],
                summary="",
                body=row[3],
                category="feature",
                published_at=_as_aware_datetime(row[4]),
                status=status_values.get(row[7], "draft"),
                author_id=row[8],
            )
            Article.objects.using(database).filter(pk=article.pk).update(
                created_at=_as_aware_datetime(row[5]),
                updated_at=_as_aware_datetime(row[6]),
            )

    if old_source_table in tables:
        source_rows = _read_legacy_rows(
            connection,
            old_source_table,
            ("id", "agency", "reference", "url", "occurrence_date", "aircraft_type", "flight_phase"),
        )
        for row in source_rows:
            AviationOccurrence.objects.using(database).create(
                pk=row[0],
                source_agency=row[1],
                source_reference=row[2],
                source_url=row[3],
                occurred_on=row[4],
                aircraft_type=row[5],
                flight_phase=row[6],
            )

    if old_source_table in tables:
        schema_editor.execute(f"DROP TABLE {connection.ops.quote_name(old_source_table)}")
    if old_post_table in tables:
        schema_editor.execute(f"DROP TABLE {connection.ops.quote_name(old_post_table)}")

    if article_rows or old_source_table in tables:
        sequence_sql = connection.ops.sequence_reset_sql(
            no_style(),
            [Article, AviationOccurrence, Publication] if publication else [AviationOccurrence],
        )
        for statement in sequence_sql:
            schema_editor.execute(statement)


class Migration(migrations.Migration):
    dependencies = [
        ("publishing", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(import_legacy_lesson_records, migrations.RunPython.noop),
    ]
