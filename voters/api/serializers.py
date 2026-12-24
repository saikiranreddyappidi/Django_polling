# polls/serializers.py
from django.contrib.auth.models import Group, User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from ..models import Question, Choice, Vote

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        voters, _ = Group.objects.get_or_create(name="Voters")
        user.groups.add(voters)
        return user

class ChoiceSerializer(serializers.ModelSerializer):
    votes_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Choice
        fields = ["id", "question", "choice_text", "votes_count"]
        read_only_fields = ["question"]

class QuestionSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source="created_by.username")
    choices = ChoiceSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "question_text", "pub_date", "created_by", "choices"]
        read_only_fields = ["pub_date"]

class VoteSerializer(serializers.Serializer):
    choice = serializers.PrimaryKeyRelatedField(queryset=Choice.objects.all())