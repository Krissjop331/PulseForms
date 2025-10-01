from rest_framework import serializers
from .models import Poll, Question, Choice, Answer

class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ('id', 'text')

class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ('id', 'text', 'choices')

class PollSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Poll
        fields = ('id', 'title', 'description', 'start_date', 'end_date', 'is_active', 'questions')

class AnswerSerializer(serializers.ModelSerializer):
    choices = serializers.PrimaryKeyRelatedField(
        queryset=Choice.objects.all(), many=True, required=False
    )

    class Meta:
        model = Answer
        fields = ('id', 'question', 'choices', 'text')

    def create(self, validated_data):
        user = self.context['request'].user
        choices = validated_data.pop('choices', [])
        answer = Answer.objects.create(user=user, **validated_data)
        if choices:
            answer.choices.set(choices)
        return answer