from asgiref.sync import async_to_sync
from channels.db import database_sync_to_async
from channels.testing import WebsocketCommunicator
from django.contrib.auth.models import Permission, User
from django.test import TransactionTestCase
from django.urls import reverse
from django.utils import timezone
from .consumers import ResultsConsumer
from .models import Choice, Question, Vote


class LiveResultsTests(TransactionTestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="voter", password="test-pass")
        self.user.user_permissions.add(
            Permission.objects.get(codename="add_vote"),
        )
        self.question = Question.objects.create(
            question_text="Favorite color?",
            pub_date=timezone.now(),
        )
        self.choice = Choice.objects.create(
            question=self.question,
            choice_text="Blue",
        )
        self.client.force_login(self.user)

    def test_vote_creates_vote_record_and_returns_choice_count(self):
        response = self.client.post(
            reverse("voters:vote", args=[self.question.pk]),
            {"choice": self.choice.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Vote.objects.filter(question=self.question).count(), 1)
        self.assertEqual(response.context["votes"], 1)

    def test_live_results_renders_options_and_existing_vote_count(self):
        Vote.objects.create(
            question=self.question,
            choice=self.choice,
            user=self.user,
        )

        response = self.client.get(
            reverse("voters:live_results", args=[self.question.pk]),
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["initial_results"], [{
            "id": self.choice.pk,
            "choice_text": "Blue",
            "votes_count": 1,
        }])

    def test_websocket_sends_initial_results_and_group_updates(self):
        async def receive_results():
            communicator = WebsocketCommunicator(
                ResultsConsumer.as_asgi(),
                f"/ws/questions/{self.question.pk}/results/",
            )
            communicator.scope.update({
                "url_route": {"kwargs": {"question_id": self.question.pk}},
                "user": self.user,
            })
            connected, _ = await communicator.connect()
            self.assertTrue(connected)
            initial = await communicator.receive_json_from()

            await database_sync_to_async(Vote.objects.create)(
                question=self.question,
                choice=self.choice,
                user=self.user,
            )
            updated = await communicator.receive_json_from()
            await communicator.disconnect()
            return initial, updated

        initial, updated = async_to_sync(receive_results)()

        self.assertEqual(initial, [{
            "id": self.choice.pk,
            "choice_text": "Blue",
            "votes_count": 0,
        }])
        self.assertEqual(updated, [{
            "id": self.choice.pk,
            "choice_text": "Blue",
            "votes_count": 1,
        }])


