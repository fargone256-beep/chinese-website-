from django.db import models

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
    completed = models.BooleanField(default=False)


class StudentAnswer(models.Model):
    attempt = models.ForeignKey(ExaminationAttempt, related_name='answers', on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey('questions.AnswerOption', null=True, blank=True, on_delete=models.SET_NULL)
    text_answer = models.CharField(max_length=1000, blank=True)
    is_correct = models.BooleanField(default=False)
