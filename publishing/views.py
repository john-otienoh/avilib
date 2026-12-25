from django.shortcuts import get_object_or_404, render

from .models import Article


def article_list(request):
    articles = Article.published.select_related("author", "publication")
    return render(request, "publishing/article_list.html", {"articles": articles})


def article_detail(request, year, month, day, slug):
    article = get_object_or_404(
        Article.published.select_related("author", "publication"),
        published_at__year=year,
        published_at__month=month,
        published_at__day=day,
        slug=slug,
    )
    canonical_url = request.build_absolute_uri(article.get_absolute_url())
    return render(
        request,
        "publishing/article_detail.html",
        {"article": article, "canonical_url": canonical_url},
    )
