from django.urls import path

from . import views

app_name = "publishing"

urlpatterns = [
    path("", views.article_list, name="article_list"),
    path(
        "<int:year>/<int:month>/<int:day>/<slug:slug>/",
        views.article_detail,
        name="article_detail",
    ),
]
