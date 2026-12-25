from django.urls import path

from . import views

app_name = "lessons"

urlpatterns = [
    path("", views.post_list, name="lesson_list"),
    path("<int:id>/", views.post_detail, name="lesson_detail"),
]
