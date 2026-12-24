from .models import AccountRequest


def pending_requests(request):
    user = getattr(request, "user", None)
    if not (user and user.is_authenticated and user.is_kb_admin):
        return {}
    return {"pending_request_count": AccountRequest.objects.filter(status=AccountRequest.Status.PENDING).count()}
