from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


# Create your models here.
class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Post.Status.PUBLISHED)

class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DF", "Draft"
        REVIEW = "RW", "Review"
        PUBLISHED = "PB", "Published"


    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=250)
    body = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lessons_posts"
    )
    publish = models.DateTimeField(default=timezone.now)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    status = models.CharField(
        max_length=2,
        choices=Status,
        default=Status.DRAFT
    )

    objects = models.Manager() # The default manager.
    published = PublishedManager()
    
    class Meta:
        ordering = ("-publish",)
        indexes = (
            models.Index(fields=["-publish"]),
        )
        constraints = (
            models.CheckConstraint(
                condition=~models.Q(title__iexact="QWERTY"),
                name="title_contains_qwerty"
            ),
        )

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse(
            'lessons:lesson_detail',
            args=[self.id]
        )

class SourceReport(models.Model):
    class FlightPhase(models.TextChoices):
        BOARDING = "boarding", "Boarding"
        PUSHBACK_TOWING = "pushback_towing", "Pushback / Towing"
        TAXI = "taxi", "Taxi"
        TAKEOFF = "takeoff", "Takeoff"
        INITIAL_CLIMB = "initial_climb", "Initial Climb"
        CLIMB_TO_CRUISE = "climb_to_cruise", "Climb to Cruise"
        CRUISE = "cruise", "Cruise"
        DESCENT = "descent", "Descent"
        APPROACH = "approach", "Approach"
        FINAL_APPROACH = "final_approach", "Final Approach"
        LANDING = "landing", "Landing"
        TAXI_IN = "taxi_in", "Taxi-in"
        PARKING_DEBOARDING = "parking_deboarding", "Parking / Deboarding"

    agency = models.CharField(max_length=200)
    reference = models.CharField(max_length=200)
    url = models.URLField()
    occurrence_date = models.DateField()
    aircraft_type = models.CharField(max_length=100)
    flight_phase = models.CharField(
        max_length=100,
        choices=FlightPhase,
        default=FlightPhase.BOARDING,
    )


    class Meta:
        ordering = ("-occurrence_date",)

    def __str__(self):
        return f"{self.agency} {self.reference}"
