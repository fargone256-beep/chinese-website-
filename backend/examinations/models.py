from django.db import models
from students.models import Student
from questions.models import Question


class ExaminationAttempt(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    hsk_level = models.CharField(max_length=4)
    syllabus = models.CharField(max_length=3)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    score = models.IntegerField(default=0)
    maximum_score = models.IntegerField(default=200)
    passing_score = models.IntegerField(default=120)
    duration_seconds = models.PositiveIntegerField(default=2100)
    completed = models.BooleanField(default=False)


class ExaminationQuestion(models.Model):
    attempt = models.ForeignKey(
        ExaminationAttempt, related_name='exam_questions', on_delete=models.CASCADE
    )
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    position = models.PositiveIntegerField()

    class Meta:
        ordering = ['position']
        constraints = [
            models.UniqueConstraint(
                fields=['attempt', 'question'],
                name='unique_question_per_examination',
            ),
            models.UniqueConstraint(
                fields=['attempt', 'position'],
                name='unique_position_per_examination',
            ),
        ]


class StudentAnswer(models.Model):
    attempt = models.ForeignKey(ExaminationAttempt, related_name='answers', on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey('questions.AnswerOption', null=True, blank=True, on_delete=models.SET_NULL)
    text_answer = models.CharField(max_length=1000, blank=True)
    is_correct = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['attempt', 'question'],
                name='unique_answer_per_examination_question',
            )
        ]
