from django.http import JsonResponse


def healthz(request):
    """Liveness probe for Render. Must return 200 without touching the DB."""
    return JsonResponse({"status": "ok"})
