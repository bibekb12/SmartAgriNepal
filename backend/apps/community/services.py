from django.db import transaction

from apps.notifications.services import notify_consultation_answered

from .models import ConsultationAnswer, ConsultationQuery


@transaction.atomic
def create_consultation_answer(*, query: ConsultationQuery, expert, body: str) -> ConsultationAnswer:
    answer = ConsultationAnswer.objects.create(
        query=query,
        expert=expert,
        body=body.strip(),
    )

    if query.status == ConsultationQuery.Status.OPEN:
        query.status = ConsultationQuery.Status.ANSWERED
        query.save(update_fields=["status", "updated_at"])

    if query.farmer_id != expert.id:
        expert_profile = getattr(expert, "expert_profile", None)
        expert_name = getattr(expert_profile, "full_name", None) or expert.email
        notify_consultation_answered(
            farmer=query.farmer,
            query_id=query.id,
            expert_name=expert_name,
            query_title=query.title,
        )

    return answer