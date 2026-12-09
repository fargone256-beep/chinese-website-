from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from students.models import Student
from questions.models import Question, AnswerOption
from .models import ExaminationAttempt, StudentAnswer
from .serializers import ExaminationAttemptSerializer


@api_view(['POST'])
def start_attempt(request):
    internal_id = request.data.get('student_id')
    level = request.data.get('hsk_level', 'HSK1')
    try:
        student = Student.objects.get(internal_id=internal_id)
    except (Student.DoesNotExist, ValueError, TypeError):
        return Response({'detail': 'Valid student is required.'}, status=status.HTTP_400_BAD_REQUEST)
    attempt = ExaminationAttempt.objects.create(
        student=student, hsk_level=level, syllabus=request.data.get('syllabus', '3.0'),
        maximum_score=200 if level == 'HSK1' else 300,
    )
    return Response(ExaminationAttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def submit_attempt(request, attempt_id):
    try:
        attempt = ExaminationAttempt.objects.get(id=attempt_id)
    except ExaminationAttempt.DoesNotExist:
        return Response({'detail': 'Attempt not found.'}, status=status.HTTP_404_NOT_FOUND)
    if attempt.completed:
        return Response(ExaminationAttemptSerializer(attempt).data)

    total = 0
    correct = 0
    for item in request.data.get('answers', []):
        question = Question.objects.filter(id=item.get('question')).first()
        if not question:
            continue
        option = AnswerOption.objects.filter(id=item.get('selected_option'), question=question).first()
        is_correct = bool(option and option.is_correct)
        if is_correct:
            correct += 1
        StudentAnswer.objects.update_or_create(
            attempt=attempt, question=question,
            defaults={'selected_option': option, 'text_answer': item.get('text_answer', ''), 'is_correct': is_correct},
        )
    question_count = max(1, attempt.answers.count())
    attempt.score = round(correct * attempt.maximum_score / question_count)
    attempt.submitted_at = timezone.now()
    attempt.completed = True
    attempt.save()
    return Response(ExaminationAttemptSerializer(attempt).data)


@api_view(['GET'])
def attempt_detail(request, attempt_id):
    try:
        attempt = ExaminationAttempt.objects.get(id=attempt_id)
    except ExaminationAttempt.DoesNotExist:
        return Response({'detail': 'Attempt not found.'}, status=status.HTTP_404_NOT_FOUND)
    return Response(ExaminationAttemptSerializer(attempt).data)
