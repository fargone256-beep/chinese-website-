from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from questions.models import AnswerOption, Question
from students.models import Student
from .models import ExaminationAttempt


class MockExaminationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student = Student.objects.create(
            full_name='Exam Student',
            index_number='EXAM-001',
            hsk_level='HSK1',
        )
        self.questions = []
        self.correct_options = []
        for index, (prompt, answer) in enumerate([
            ('水', 'water'),
            ('朋友', 'friend'),
        ]):
            question = Question.objects.create(
                prompt=prompt,
                pinyin=f'pinyin-{index}',
                translation=answer,
                hsk_level='HSK1',
                syllabus='3.0',
                category='vocabulary',
                explanation=f'Explanation for {answer}',
            )
            correct = AnswerOption.objects.create(
                question=question,
                label='A',
                text=answer,
                is_correct=True,
            )
            AnswerOption.objects.create(
                question=question,
                label='B',
                text='incorrect',
                is_correct=False,
            )
            self.questions.append(question)
            self.correct_options.append(correct)

    def start_attempt(self):
        response = self.client.post(
            '/api/attempts/start/',
            {'student_id': str(self.student.internal_id), 'hsk_level': 'HSK1'},
            format='json',
        )
        self.assertIn(response.status_code, [200, 201])
        return response.data

    def test_start_builds_a_persistent_exam_without_exposing_answer_keys(self):
        attempt = self.start_attempt()

        self.assertEqual(attempt['total_questions'], 2)
        self.assertEqual(attempt['duration_seconds'], 35 * 60)
        self.assertFalse(attempt['is_full_length'])
        self.assertEqual(len(attempt['questions']), 2)
        self.assertNotIn('pinyin', attempt['questions'][0])
        self.assertNotIn('explanation', attempt['questions'][0])
        self.assertNotIn('is_correct', attempt['questions'][0]['options'][0])

        active = self.client.get('/api/attempts/active/', {
            'student_id': str(self.student.internal_id),
            'hsk_level': 'HSK1',
        })
        self.assertEqual(active.data['attempt']['id'], attempt['id'])

    def test_active_endpoint_returns_null_attempt_when_none_exists(self):
        response = self.client.get('/api/attempts/active/', {
            'student_id': str(self.student.internal_id),
            'hsk_level': 'HSK1',
        })

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.data['attempt'])

    def test_answers_persist_and_server_scores_submission(self):
        attempt = self.start_attempt()
        save = self.client.post(
            f"/api/attempts/{attempt['id']}/answers/",
            {
                'student_id': str(self.student.internal_id),
                'answers': [{
                    'question': self.questions[0].id,
                    'selected_option': self.correct_options[0].id,
                }],
            },
            format='json',
        )
        self.assertEqual(save.status_code, 200)

        detail = self.client.get(
            f"/api/attempts/{attempt['id']}/?student_id={self.student.internal_id}"
        )
        saved = next(answer for answer in detail.data['answers']
                     if answer['question'] == self.questions[0].id)
        self.assertEqual(saved['selected_option'], self.correct_options[0].id)
        self.assertNotIn('is_correct', saved)

        result = self.client.post(
            f"/api/attempts/{attempt['id']}/submit/",
            {
                'student_id': str(self.student.internal_id),
                'answers': [{
                    'question': self.questions[0].id,
                    'selected_option': self.correct_options[0].id,
                }],
            },
            format='json',
        )
        self.assertEqual(result.status_code, 200)
        self.assertTrue(result.data['completed'])
        self.assertEqual(result.data['score'], 100)
        self.assertEqual(result.data['correct_count'], 1)
        self.assertEqual(result.data['unanswered_count'], 1)
        self.assertFalse(result.data['passed'])
        self.assertIn('explanation', result.data['answers'][0])

        duplicate = self.client.post(
            f"/api/attempts/{attempt['id']}/submit/",
            {
                'student_id': str(self.student.internal_id),
                'answers': [{
                    'question': self.questions[0].id,
                    'selected_option': None,
                }],
            },
            format='json',
        )
        self.assertEqual(duplicate.data['score'], 100)

    def test_expired_attempt_is_autosubmitted_and_rejects_late_answers(self):
        attempt_data = self.start_attempt()
        attempt = ExaminationAttempt.objects.get(id=attempt_data['id'])
        attempt.started_at = timezone.now() - timedelta(seconds=attempt.duration_seconds + 1)
        attempt.save(update_fields=['started_at'])

        response = self.client.post(
            f'/api/attempts/{attempt.id}/answers/',
            {
                'student_id': str(self.student.internal_id),
                'answers': [{
                    'question': self.questions[0].id,
                    'selected_option': self.correct_options[0].id,
                }],
            },
            format='json',
        )
        self.assertEqual(response.status_code, 409)
        self.assertTrue(response.data['completed'])
        self.assertEqual(response.data['score'], 0)
        self.assertEqual(response.data['unanswered_count'], 2)
