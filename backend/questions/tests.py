from django.test import TestCase
from rest_framework.test import APIClient
from students.models import Student
from .models import AnswerOption, Question, QuizAttempt, QuizResponse


class StudentProgressTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student = Student.objects.create(
            full_name='Practice Student',
            index_number='PROGRESS-001',
            hsk_level='HSK1',
        )
        self.question = Question.objects.create(
            prompt='水',
            pinyin='shuǐ',
            translation='water',
            hsk_level='HSK1',
            category='vocabulary',
        )
        self.correct = AnswerOption.objects.create(
            question=self.question, label='A', text='water', is_correct=True
        )
        self.incorrect = AnswerOption.objects.create(
            question=self.question, label='B', text='tea', is_correct=False
        )

    def test_new_student_starts_with_zero_progress(self):
        response = self.client.get(
            f'/api/students/{self.student.internal_id}/progress/'
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['questions_attempted'], 0)
        self.assertEqual(response.data['average_score'], 0)
        self.assertEqual(response.data['readiness_percent'], 0)
        self.assertEqual(response.data['vocabulary_mastered'], 0)

    def test_submitted_quiz_updates_saved_progress(self):
        response = self.client.post(
            '/api/questions/grade/',
            {
                'student_id': str(self.student.internal_id),
                'answers': [
                    {'question': self.question.id, 'selected_option': self.correct.id},
                ],
            },
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['score'], 1)
        self.assertEqual(QuizAttempt.objects.filter(student=self.student).count(), 1)
        self.assertEqual(QuizResponse.objects.filter(attempt__student=self.student).count(), 1)

        progress = self.client.get(
            f'/api/students/{self.student.internal_id}/progress/'
        )
        self.assertEqual(progress.data['questions_attempted'], 1)
        self.assertEqual(progress.data['correct_answers'], 1)
        self.assertEqual(progress.data['average_score'], 100)
        self.assertEqual(progress.data['vocabulary_mastered'], 0)
        for _ in range(2):
            self.client.post(
                '/api/questions/grade/',
                {
                    'student_id': str(self.student.internal_id),
                    'answers': [
                        {'question': self.question.id, 'selected_option': self.correct.id},
                    ],
                },
                format='json',
            )
        progress = self.client.get(
            f'/api/students/{self.student.internal_id}/progress/'
        )
        self.assertEqual(progress.data['vocabulary_mastered'], 1)
