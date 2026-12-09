from django.db import models

import uuid
from django.db import models


class Student(models.Model):
    LEVEL_CHOICES = [('HSK1', 'HSK 1'), ('HSK2', 'HSK 2')]
    full_name = models.CharField(max_length=150)
    index_number = models.CharField(max_length=50, unique=True)
    hsk_level = models.CharField(max_length=4, choices=LEVEL_CHOICES)
    email = models.EmailField(blank=True)
    internal_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.full_name} ({self.index_number})'
