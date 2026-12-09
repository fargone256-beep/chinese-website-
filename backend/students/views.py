from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import models
from django.db.models import Avg, Count
from questions.models import QuizAttempt, QuizResponse
from .models import Student
from .serializers import StudentSerializer


@api_view(['POST'])
def register(request):
    if not request.data.get('full_name') or not request.data.get('index_number'):
        return Response({'detail': 'Full name and index number are required.'}, status=status.HTTP_400_BAD_REQUEST)
    if Student.objects.filter(index_number__iexact=request.data['index_number']).exists():
        return Response({'detail': 'This index number is already registered.'}, status=status.HTTP_409_CONFLICT)
    serializer = StudentSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    student = serializer.save()
    return Response(StudentSerializer(student).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def progress(request, internal_id):
    try:
        student = Student.objects.get(internal_id=internal_id)
    except (Student.DoesNotExist, ValueError):
        return Response({'detail': 'Student not found.'}, status=status.HTTP_404_NOT_FOUND)

    attempts = QuizAttempt.objects.filter(student=student)
    responses = QuizResponse.objects.filter(attempt__student=student)
    attempted = responses.count()
    correct = responses.filter(is_correct=True).count()
    average_score = attempts.aggregate(value=Avg('correct_answers'))['value']
    average_percent = attempts.aggregate(value=Avg('total_questions'))['value']
    if average_score is not None and average_percent:
        average_percent = round(average_score * 100 / average_percent)
    else:
        average_percent = 0

    category_stats = {}
    for row in responses.values('question__category').annotate(
        total=Count('id'),
        correct_count=Count('id', filter=models.Q(is_correct=True)),
    ):
        category_stats[row['question__category']] = {
            'attempted': row['total'],
            'correct': row['correct_count'],
            'accuracy': round(row['correct_count'] * 100 / row['total']) if row['total'] else 0,
        }

    vocabulary_mastered = responses.filter(
        question__category='vocabulary'
    ).values('question_id').annotate(
        correct_tries=Count('id', filter=models.Q(is_correct=True))
    ).filter(correct_tries__gte=3).count()
    vocabulary_total = responses.filter(question__category='vocabulary').values('question_id').distinct().count()
    return Response({
        'questions_attempted': attempted,
        'correct_answers': correct,
        'incorrect_answers': attempted - correct,
        'average_score': average_percent,
        'quiz_attempts': attempts.count(),
        'vocabulary_mastered': vocabulary_mastered,
        'vocabulary_seen': vocabulary_total,
        'category_stats': category_stats,
        'readiness_percent': average_percent,
    })
