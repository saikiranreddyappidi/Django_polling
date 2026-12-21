from rest_framework import serializers
from ..models import Question, Choice


class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ['id', 'choice_text', 'question']

class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, read_only=True, source='choice_set')
    created_by = serializers.ReadOnlyField(source='created_by.username')

    class Meta:
        model = Question
        fields = ['id', 'question_text', 'pub_date', 'created_by', 'choices']