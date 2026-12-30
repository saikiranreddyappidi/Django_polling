# voters/signals.py
from django.contrib.auth.models import Group, User
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def add_new_user_to_voters(sender, instance, created, **kwargs):
    if created:
        voters, _ = Group.objects.get_or_create(name="Voters")
        instance.groups.add(voters)


# voters/signals.py (add)
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from django.db.models import Count
from .models import Choice, Vote

def question_results(question_id):
    counts = dict(
        Vote.objects.filter(question_id=question_id)
        .values_list("choice_id")
        .annotate(n=Count("id"))
    )
    return [
        {"id": c.id, "choice_text": c.choice_text, "votes_count": counts.get(c.id, 0)}
        for c in Choice.objects.filter(question_id=question_id)
    ]

@receiver(post_save, sender=Vote)
def broadcast_results(sender, instance, created, **kwargs):
    if not created:
        return
    question_id = instance.question_id

    def send():
        layer = get_channel_layer()
        async_to_sync(layer.group_send)(
            f"question_{question_id}",
            {"type": "results_update", "results": question_results(question_id)},
        )

    transaction.on_commit(send)