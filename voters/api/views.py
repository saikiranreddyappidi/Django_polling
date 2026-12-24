# polls/api_views.py
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User, Group

from ..models import Question, Choice, Vote
from .permissions import HasModelPerm, IsOwnerOrReadOnly
from .serializers import (RegisterSerializer, QuestionSerializer,
                          ChoiceSerializer, VoteSerializer)

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def perform_create(self, serializer):
        super().perform_create(serializer)
        voters, _ = Group.objects.get_or_create(name="Voters")
        serializer.instance.groups.add(voters)

class QuestionListCreateView(generics.ListCreateAPIView):
    serializer_class = QuestionSerializer
    permission_classes = [HasModelPerm]
    required_perm = "polls.add_question"

    def get_queryset(self):
        return (Question.objects.select_related("created_by")
                .prefetch_related("choices").order_by("-pub_date"))

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class QuestionDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Question.objects.select_related("created_by").prefetch_related("choices")
    serializer_class = QuestionSerializer
    permission_classes = [HasModelPerm, IsOwnerOrReadOnly]
    required_perm = "polls.change_question"

class ChoiceListCreateView(generics.ListCreateAPIView):
    serializer_class = ChoiceSerializer
    permission_classes = [HasModelPerm]
    required_perm = "polls.add_choice"

    def get_question(self):
        return get_object_or_404(Question, pk=self.kwargs["question_id"])

    def get_queryset(self):
        return (Choice.objects.filter(question_id=self.kwargs["question_id"])
                .annotate(votes_count=Count("votes")))

    def perform_create(self, serializer):
        question = self.get_question()
        if question.created_by_id != self.request.user.id:
            raise PermissionDenied("You can add choices only to your own questions.")
        serializer.save(question=question)

class ChoiceDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ChoiceSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Choice.objects.select_related("question")

    def check_owner(self, request):
        choice = self.get_object()
        if request.method not in permissions.SAFE_METHODS and \
           choice.question.created_by_id != request.user.id:
            raise PermissionDenied("Only the question owner can modify choices.")

    def update(self, request, *args, **kwargs):
        self.check_owner(request)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        self.check_owner(request)
        return super().destroy(request, *args, **kwargs)

class VoteView(APIView):
    permission_classes = [HasModelPerm]
    required_perm = "polls.add_vote"

    def post(self, request, question_id):
        question = get_object_or_404(Question, pk=question_id)
        serializer = VoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        choice = serializer.validated_data["choice"]
        if choice.question_id != question.id:
            return Response({"detail": "Choice does not belong to this question."},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            with transaction.atomic():
                Vote.objects.create(user=request.user, question=question, choice=choice)
        except IntegrityError:
            return Response({"detail": "You have already voted on this question."},
                            status=status.HTTP_409_CONFLICT)
        return Response({"detail": "Vote recorded."}, status=status.HTTP_201_CREATED)

class ResultsView(APIView):
    def get(self, request, question_id):
        question = get_object_or_404(Question, pk=question_id)
        rows = question.choice_set.annotate(votes_count=Count("votes")).values("id", "choice_text", "votes_count")
        return Response({"question": question.question_text, "results": list(rows)})