from django.db import models

from django.db import models


class Question(models.Model):
    LEVELS = [('HSK1', 'HSK 1'), ('HSK2', 'HSK 2')]
    SYLLABUS = [('2.0', 'HSK 2.0'), ('3.0', 'HSK 3.0')]
    CATEGORIES = [
        ('vocabulary', 'Vocabulary'), ('sentence', 'Sentence Comprehension'),
        ('listening', 'Listening'), ('grammar', 'Grammar'), ('reading', 'Reading'),
        ('translation', 'Translation'), ('arrangement', 'Sentence Arrangement'),
        ('fill', 'Fill in the Blank'),
    ]
    prompt = models.CharField(max_length=500)
    pinyin = models.CharField(max_length=500, blank=True)
    translation = models.CharField(max_length=500, blank=True)
    hsk_level = models.CharField(max_length=4, choices=LEVELS)
    syllabus = models.CharField(max_length=3, choices=SYLLABUS, default='3.0')
    category = models.CharField(max_length=20, choices=CATEGORIES)
    explanation = models.TextField(blank=True)
    audio_url = models.URLField(blank=True)
    verified = models.BooleanField(default=True)
    source = models.CharField(max_length=200, default='Original HSK-standard practice')
    created_at = models.DateTimeField(auto_now_add=True)


class AnswerOption(models.Model):
    question = models.ForeignKey(Question, related_name='options', on_delete=models.CASCADE)
    label = models.CharField(max_length=5)
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)


class QuizAttempt(models.Model):
    student = models.ForeignKey('students.Student', related_name='quiz_attempts', on_delete=models.CASCADE)
    hsk_level = models.CharField(max_length=4, choices=Question.LEVELS)
    total_questions = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)


class QuizResponse(models.Model):
    attempt = models.ForeignKey(QuizAttempt, related_name='responses', on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(AnswerOption, null=True, blank=True, on_delete=models.SET_NULL)
    is_correct = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['attempt', 'question'], name='unique_question_per_quiz_attempt')
        ]
