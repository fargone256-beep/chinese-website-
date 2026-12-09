from datetime import timedelta
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from students.models import Student
from questions.models import AnswerOption, Question
from .models import ExaminationAttempt, ExaminationQuestion, StudentAnswer
from .serializers import ExaminationAttemptSerializer


EXAM_CONFIG = {
    'HSK1': {'duration': 35 * 60, 'maximum': 200, 'passing': 120, 'questions': 40},
    'HSK2': {'duration': 55 * 60, 'maximum': 300, 'passing': 180, 'questions': 60},
}


def _serialize(attempt):
    return ExaminationAttemptSerializer(attempt).data


def _student_for_request(request):
    try:
        return Student.objects.get(internal_id=request.data.get('student_id'))
    except (Student.DoesNotExist, ValueError, TypeError):
        return None


def _attempt_for_request(request, attempt_id):
    try:
        student = Student.objects.get(internal_id=request.data.get('student_id')
                                      or request.query_params.get('student_id'))
        return ExaminationAttempt.objects.get(id=attempt_id, student=student), None
    except (Student.DoesNotExist, ExaminationAttempt.DoesNotExist, ValueError, TypeError):
        return None, Response(
            {'detail': 'Examination attempt not found.'},
            status=status.HTTP_404_NOT_FOUND,
        )


def _expired(attempt):
    return timezone.now() >= attempt.started_at + timedelta(seconds=attempt.duration_seconds)


def _save_answer_rows(attempt, answer_items):
    if not isinstance(answer_items, list):
        return Response({'detail': 'Answers must be a list.'}, status=status.HTTP_400_BAD_REQUEST)

    exam_question_ids = set(attempt.exam_questions.values_list('question_id', flat=True))
    prepared_answers = []
    for item in answer_items:
        if not isinstance(item, dict):
            return Response({'detail': 'Each answer must be an object.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            question_id = int(item.get('question'))
        except (TypeError, ValueError):
            return Response({'detail': 'Invalid question in submitted answers.'}, status=status.HTTP_400_BAD_REQUEST)
        if question_id not in exam_question_ids:
            return Response({'detail': 'Question does not belong to this examination.'}, status=status.HTTP_400_BAD_REQUEST)

        option_id = item.get('selected_option')
        option = None
        if option_id is not None:
            option = AnswerOption.objects.filter(
                id=option_id,
                question_id=question_id,
            ).first()
            if option is None:
                return Response({'detail': 'Selected option is invalid for this question.'}, status=status.HTTP_400_BAD_REQUEST)
        prepared_answers.append((question_id, option, item.get('text_answer', '')))

    with transaction.atomic():
        for question_id, option, text_answer in prepared_answers:
            StudentAnswer.objects.update_or_create(
                attempt=attempt,
                question_id=question_id,
                defaults={
                    'selected_option': option,
                    'text_answer': text_answer,
                    'is_correct': False,
                },
            )
    return None


def _finalize(attempt):
    with transaction.atomic():
        exam_questions = list(attempt.exam_questions.select_related('question'))
        correct_count = 0
        for exam_question in exam_questions:
            answer, _ = StudentAnswer.objects.get_or_create(
                attempt=attempt,
                question=exam_question.question,
                defaults={'selected_option': None, 'is_correct': False},
            )
            answer.is_correct = bool(answer.selected_option and answer.selected_option.is_correct)
            if answer.is_correct:
                correct_count += 1
            answer.save(update_fields=['is_correct'])

        total = len(exam_questions)
        attempt.score = round(correct_count * attempt.maximum_score / total) if total else 0
        attempt.submitted_at = timezone.now()
        attempt.completed = True
        attempt.save(update_fields=['score', 'submitted_at', 'completed'])
    return attempt


@api_view(['POST'])
def start_attempt(request):
    student = _student_for_request(request)
    if student is None:
        return Response({'detail': 'Register before starting an examination.'}, status=status.HTTP_400_BAD_REQUEST)

    level = request.data.get('hsk_level', 'HSK1')
    if level not in EXAM_CONFIG:
        return Response({'detail': 'Choose HSK 1 or HSK 2.'}, status=status.HTTP_400_BAD_REQUEST)
    syllabus = request.data.get('syllabus', '3.0')
    if syllabus not in ('2.0', '3.0'):
        return Response({'detail': 'Unsupported syllabus version.'}, status=status.HTTP_400_BAD_REQUEST)

    active_attempt = ExaminationAttempt.objects.filter(
        student=student,
        hsk_level=level,
        syllabus=syllabus,
        completed=False,
    ).order_by('-started_at').first()
    if active_attempt:
        return Response(_serialize(active_attempt))

    config = EXAM_CONFIG[level]
    question_pool = list(
        Question.objects.filter(
            hsk_level=level,
            syllabus=syllabus,
            verified=True,
        ).annotate(
            correct_key_count=Count('options', filter=Q(options__is_correct=True))
        ).filter(correct_key_count=1).order_by('?')[:config['questions']]
    )
    if not question_pool:
        return Response(
            {'detail': f'No verified {level} questions are available for syllabus {syllabus}.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    with transaction.atomic():
        attempt = ExaminationAttempt.objects.create(
            student=student,
            hsk_level=level,
            syllabus=syllabus,
            maximum_score=config['maximum'],
            passing_score=config['passing'],
            duration_seconds=config['duration'],
        )
        ExaminationQuestion.objects.bulk_create([
            ExaminationQuestion(attempt=attempt, question=question, position=index)
            for index, question in enumerate(question_pool)
        ])
    return Response(_serialize(attempt), status=status.HTTP_201_CREATED)


@api_view(['GET'])
def active_attempt(request):
    try:
        student = Student.objects.get(internal_id=request.query_params.get('student_id'))
    except (Student.DoesNotExist, ValueError, TypeError):
        return Response({'detail': 'Registered student is required.'}, status=status.HTTP_400_BAD_REQUEST)
    level = request.query_params.get('hsk_level', 'HSK1')
    syllabus = request.query_params.get('syllabus', '3.0')
    if level not in EXAM_CONFIG:
        return Response({'detail': 'Choose HSK 1 or HSK 2.'}, status=status.HTTP_400_BAD_REQUEST)
    attempt = ExaminationAttempt.objects.filter(
        student=student,
        hsk_level=level,
        syllabus=syllabus,
        completed=False,
    ).order_by('-started_at').first()
    return Response({'attempt': _serialize(attempt) if attempt else None})


@api_view(['POST'])
def save_answers(request, attempt_id):
    attempt, error = _attempt_for_request(request, attempt_id)
    if error:
        return error
    if attempt.completed:
        return Response(_serialize(attempt), status=status.HTTP_409_CONFLICT)
    if _expired(attempt):
        _finalize(attempt)
        return Response(_serialize(attempt), status=status.HTTP_409_CONFLICT)

    error = _save_answer_rows(attempt, request.data.get('answers', []))
    if error:
        return error
    return Response(_serialize(attempt))


@api_view(['POST'])
def submit_attempt(request, attempt_id):
    attempt, error = _attempt_for_request(request, attempt_id)
    if error:
        return error
    if attempt.completed:
        return Response(_serialize(attempt))
    if not _expired(attempt):
        error = _save_answer_rows(attempt, request.data.get('answers', []))
        if error:
            return error
    _finalize(attempt)
    return Response(_serialize(attempt))


@api_view(['GET'])
def attempt_detail(request, attempt_id):
    try:
        student = Student.objects.get(internal_id=request.query_params.get('student_id'))
        attempt = ExaminationAttempt.objects.get(id=attempt_id, student=student)
    except (Student.DoesNotExist, ExaminationAttempt.DoesNotExist, ValueError, TypeError):
        return Response({'detail': 'Examination attempt not found.'}, status=status.HTTP_404_NOT_FOUND)
    return Response(_serialize(attempt))
