from django.utils import timezone
from rest_framework import serializers
from questions.models import AnswerOption
from questions.serializers import AnswerOptionSerializer
from .models import ExaminationAttempt, ExaminationQuestion, StudentAnswer


class ExamQuestionSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='question.id', read_only=True)
    prompt = serializers.CharField(source='question.prompt', read_only=True)
    hsk_level = serializers.CharField(source='question.hsk_level', read_only=True)
    category = serializers.CharField(source='question.category', read_only=True)
    audio_url = serializers.CharField(source='question.audio_url', read_only=True)
    options = serializers.SerializerMethodField()

    class Meta:
        model = ExaminationQuestion
        fields = ['id', 'position', 'prompt', 'hsk_level', 'category', 'audio_url', 'options']

    def get_options(self, obj):
        return AnswerOptionSerializer(obj.question.options.all(), many=True).data


class ExaminationAttemptSerializer(serializers.ModelSerializer):
    questions = serializers.SerializerMethodField()
    answers = serializers.SerializerMethodField()
    remaining_seconds = serializers.SerializerMethodField()
    total_questions = serializers.SerializerMethodField()
    required_question_count = serializers.SerializerMethodField()
    is_full_length = serializers.SerializerMethodField()
    passed = serializers.SerializerMethodField()
    correct_count = serializers.SerializerMethodField()
    incorrect_count = serializers.SerializerMethodField()
    unanswered_count = serializers.SerializerMethodField()

    class Meta:
        model = ExaminationAttempt
        fields = [
            'id', 'hsk_level', 'syllabus', 'started_at', 'submitted_at',
            'score', 'maximum_score', 'passing_score', 'duration_seconds',
            'completed', 'passed', 'remaining_seconds', 'total_questions',
            'required_question_count', 'is_full_length', 'correct_count',
            'incorrect_count', 'unanswered_count', 'questions', 'answers',
        ]

    def get_questions(self, obj):
        return ExamQuestionSerializer(
            obj.exam_questions.select_related('question').prefetch_related('question__options'),
            many=True,
        ).data

    def get_answers(self, obj):
        answers = obj.answers.select_related('question', 'selected_option').all()
        answer_by_question = {answer.question_id: answer for answer in answers}
        if not obj.completed:
            return [
                {
                    'question': question.question_id,
                    'selected_option': answer_by_question[question.question_id].selected_option_id
                    if question.question_id in answer_by_question else None,
                }
                for question in obj.exam_questions.all()
            ]
        result = []
        for exam_question in obj.exam_questions.select_related('question').all():
            answer = answer_by_question.get(exam_question.question_id)
            correct_option = AnswerOption.objects.filter(
                question=exam_question.question,
                is_correct=True,
            ).first()
            result.append({
                'question': exam_question.question_id,
                'selected_option': answer.selected_option_id if answer else None,
                'selected_text': answer.selected_option.text if answer and answer.selected_option else '',
                'is_correct': bool(answer and answer.is_correct),
                'correct_option': correct_option.id if correct_option else None,
                'correct_text': correct_option.text if correct_option else '',
                'explanation': exam_question.question.explanation,
                'pinyin': exam_question.question.pinyin,
                'translation': exam_question.question.translation,
            })
        return result

    def get_remaining_seconds(self, obj):
        if obj.completed:
            return 0
        elapsed = (timezone.now() - obj.started_at).total_seconds()
        return max(0, obj.duration_seconds - int(elapsed))

    def get_total_questions(self, obj):
        return obj.exam_questions.count()

    def get_required_question_count(self, obj):
        return 40 if obj.hsk_level == 'HSK1' else 60

    def get_is_full_length(self, obj):
        return self.get_total_questions(obj) >= self.get_required_question_count(obj)

    def get_passed(self, obj):
        return (
            obj.completed
            and self.get_is_full_length(obj)
            and obj.score >= obj.passing_score
        )

    def get_correct_count(self, obj):
        if not obj.completed:
            return None
        return obj.answers.filter(is_correct=True).count()

    def get_incorrect_count(self, obj):
        if not obj.completed:
            return None
        return obj.answers.filter(
            selected_option__isnull=False,
            is_correct=False,
        ).count()

    def get_unanswered_count(self, obj):
        if not obj.completed:
            return None
        return obj.answers.filter(selected_option__isnull=True).count()
