from rest_framework import serializers
from .models import AnswerOption, Question


class AnswerOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnswerOption
        fields = ['id', 'label', 'text']


class QuestionSerializer(serializers.ModelSerializer):
    options = AnswerOptionSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ['id', 'prompt', 'pinyin', 'translation', 'hsk_level', 'syllabus',
                  'category', 'explanation', 'audio_url', 'source', 'options']
