from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from students.models import Student
from .models import AnswerOption, Question, QuizAttempt, QuizResponse
from .serializers import QuestionSerializer


@api_view(['GET'])
def question_list(request):
    level = request.query_params.get('level', 'HSK1')
    category = request.query_params.get('category')
    syllabus = request.query_params.get('syllabus')
    limit = int(request.query_params.get('limit', 20))
    questions = Question.objects.filter(hsk_level=level, verified=True)
    if syllabus:
        questions = questions.filter(syllabus=syllabus)
    if category:
        questions = questions.filter(category=category)
    questions = questions.order_by('?')[:max(1, min(limit, 60))]
    return Response(QuestionSerializer(questions, many=True).data)


@api_view(['POST'])
def grade_answers(request):
    review = []
    correct_count = 0
    valid_answers = []
    for item in request.data.get('answers', []):
        question = Question.objects.filter(id=item.get('question')).first()
        if not question:
            continue
        selected = AnswerOption.objects.filter(
            id=item.get('selected_option'), question=question
        ).first()
        correct = AnswerOption.objects.filter(question=question, is_correct=True).first()
        is_correct = bool(selected and selected.is_correct)
        if is_correct:
            correct_count += 1
        valid_answers.append((question, selected, is_correct))
        review.append({
            'question': question.id,
            'is_correct': is_correct,
            'selected_option': selected.id if selected else None,
            'correct_option': correct.id if correct else None,
            'correct_text': correct.text if correct else '',
            'explanation': question.explanation,
        })
    result = {'score': correct_count, 'total': len(review), 'review': review}
    student_id = request.data.get('student_id')
    if student_id and valid_answers:
        try:
            student = Student.objects.get(internal_id=student_id)
        except (Student.DoesNotExist, ValueError, TypeError):
            return Response({'detail': 'Student not found.'}, status=status.HTTP_404_NOT_FOUND)
        level = valid_answers[0][0].hsk_level
        with transaction.atomic():
            attempt = QuizAttempt.objects.create(
                student=student,
                hsk_level=level,
                total_questions=len(valid_answers),
                correct_answers=correct_count,
            )
            QuizResponse.objects.bulk_create([
                QuizResponse(
                    attempt=attempt,
                    question=question,
                    selected_option=selected,
                    is_correct=is_correct,
                )
                for question, selected, is_correct in valid_answers
            ])
        result['attempt_id'] = attempt.id
    return Response(result)
