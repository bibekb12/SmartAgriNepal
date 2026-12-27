from django.utils import timezone

from .models import Notification


def create_notification(
    *,
    user,
    message: str,
    kind: str = Notification.Kind.SYSTEM,
    title: str = "",
    target_url: str = "",
) -> Notification:
    return Notification.objects.create(
        user=user,
        kind=kind,
        title=title,
        message=message,
        target_url=target_url,
    )


def notify_consultation_answered(*, farmer, query_id: int, expert_name: str, query_title: str) -> Notification:
    return create_notification(
        user=farmer,
        kind=Notification.Kind.CONSULTATION_REPLY,
        title="Expert replied to your question",
        message=f"{expert_name} answered your query: \"{query_title}\".",
        target_url=f"/consultations/{query_id}",
    )


def mark_notification_read(notification: Notification) -> Notification:
    if not notification.is_read:
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save(update_fields=["is_read", "read_at"])
    return notification


def mark_all_notifications_read(user) -> int:
    now = timezone.now()
    return Notification.objects.filter(user=user, is_read=False).update(
        is_read=True,
        read_at=now,
    )