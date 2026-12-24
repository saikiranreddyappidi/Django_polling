# polls/tests_api.py
from django.contrib.auth.models import User, Group
from django.core.management import call_command
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from ..models import Question, Choice

def auth(client, user):
    token = RefreshToken.for_user(user).access_token
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

class APIRoleTests(APITestCase):
    def setUp(self):
        call_command("setup_roles")
        self.voter = User.objects.create_user("v", password="x")
        self.voter.groups.add(Group.objects.get(name="Voters"))
        self.creator = User.objects.create_user("c", password="x")
        self.creator.groups.add(Group.objects.get(name="Creators"))
        self.q = Question.objects.create(question_text="Q?", created_by=self.creator)
        self.choice = Choice.objects.create(question=self.q, choice_text="A")

    def test_registration_assigns_voters_group(self):
        r = self.client.post("/api/v1/auth/register/", {
            "username": "new_voter",
            "email": "new_voter@example.com",
            "password": "StrongPass123!",
        })

        self.assertEqual(r.status_code, 201)
        user = User.objects.get(username="new_voter")
        self.assertTrue(user.groups.filter(name="Voters").exists())

    def test_anonymous_gets_401(self):
        self.assertEqual(self.client.get("/api/v1/questions/").status_code, 401)

    def test_voter_cannot_create_question(self):
        auth(self.client, self.voter)
        r = self.client.post("/api/v1/questions/", {"question_text": "New"})
        self.assertEqual(r.status_code, 403)

    def test_creator_creates_question(self):
        auth(self.client, self.creator)
        r = self.client.post("/api/v1/questions/", {"question_text": "New"})
        self.assertEqual(r.status_code, 201)

    def test_voter_votes_once(self):
        auth(self.client, self.voter)
        url = f"/api/v1/questions/{self.q.id}/vote/"
        self.assertEqual(self.client.post(url, {"choice": self.choice.id}).status_code, 201)
        self.assertEqual(self.client.post(url, {"choice": self.choice.id}).status_code, 409)