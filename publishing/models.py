from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Publication(models.Model):
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_publications",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class PublishedArticleManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Article.Status.PUBLISHED)


class Article(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_REVIEW = "review", "In review"
        PUBLISHED = "published", "Published"

    class Category(models.TextChoices):
        NEWS = "news", "News"
        ANALYSIS = "analysis", "Analysis"
        FEATURE = "feature", "Feature"
        INTERVIEW = "interview", "Interview"
        OPINION = "opinion", "Opinion"
        RESEARCH = "research", "Research"
        COMMENTARY = "commentary", "Industry commentary"

    publication = models.ForeignKey(
        Publication,
        on_delete=models.PROTECT,
        related_name="articles",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="authored_articles",
    )
    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=250, unique_for_date="published_at")
    summary = models.TextField(blank=True)
    body = models.TextField()
    category = models.CharField(
        max_length=20,
        choices=Category,
        default=Category.FEATURE,
    )
    status = models.CharField(
        max_length=16,
        choices=Status,
        default=Status.DRAFT,
    )
    published_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = models.Manager()
    published = PublishedArticleManager()

    class Meta:
        ordering = ("-published_at",)
        indexes = (models.Index(fields=("-published_at",)),)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse(
            "publishing:article_detail",
            kwargs={
                "year": self.published_at.year,
                "month": self.published_at.month,
                "day": self.published_at.day,
                "slug": self.slug,
            },
        )


class AviationOccurrence(models.Model):
    class FlightPhase(models.TextChoices):
        BOARDING = "boarding", "Boarding"
        PUSHBACK_TOWING = "pushback_towing", "Pushback / Towing"
        TAXI = "taxi", "Taxi"
        TAKEOFF = "takeoff", "Takeoff"
        INITIAL_CLIMB = "initial_climb", "Initial climb"
        CLIMB_TO_CRUISE = "climb_to_cruise", "Climb to cruise"
        CRUISE = "cruise", "Cruise"
        DESCENT = "descent", "Descent"
        APPROACH = "approach", "Approach"
        FINAL_APPROACH = "final_approach", "Final approach"
        LANDING = "landing", "Landing"
        TAXI_IN = "taxi_in", "Taxi in"
        PARKING_DEBOARDING = "parking_deboarding", "Parking / deboarding"

    source_agency = models.CharField(max_length=200)
    source_reference = models.CharField(max_length=200)
    source_url = models.URLField()
    occurred_on = models.DateField()
    aircraft_type = models.CharField(max_length=100)
    flight_phase = models.CharField(
        max_length=100,
        choices=FlightPhase,
        default=FlightPhase.BOARDING,
    )
    articles = models.ManyToManyField(
        Article,
        blank=True,
        related_name="aviation_occurrences",
    )

    class Meta:
        ordering = ("-occurred_on",)

    def __str__(self):
        return f"{self.source_agency} {self.source_reference}"
