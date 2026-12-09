from rest_framework import serializers
from .models import Student


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['internal_id', 'full_name', 'index_number', 'hsk_level', 'email', 'created_at']
        read_only_fields = ['internal_id', 'created_at']
