from rest_framework import serializers
from .models import ExaminationAttempt, StudentAnswer


class StudentAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentAnswer
        fields = ['question', 'selected_option', 'text_answer', 'is_correct']
        read_only_fields = ['is_correct']


class ExaminationAttemptSerializer(serializers.ModelSerializer):
    answers = StudentAnswerSerializer(many=True, read_only=True)

    class Meta:
        model = ExaminationAttempt
        fields = ['id', 'hsk_level', 'syllabus', 'started_at', 'submitted_at',
                  'score', 'maximum_score', 'completed', 'answers']
