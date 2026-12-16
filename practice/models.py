from django.db import models


class Student(models.Model):
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)


class Skills(models.Model):
    name = models.CharField(max_length=200, unique=True)


class Questions(models.Model):
    skill = models.ForeignKey(Skills, on_delete=models.CASCADE, related_name="questions")
    prompt = models.TextField()
    answer = models.CharField(max_length=200)
    difficulty = models.PositiveSmallIntegerField()


class Attempts(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="attempts")
    questions = models.ForeignKey(Questions, on_delete=models.CASCADE)
    submitted_answer = models.CharField(max_length=200)
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)


class Mastery(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="mastery")
    skill = models.ForeignKey(Skills, on_delete=models.CASCADE)
    score = models.FloatField(default=0.0)
    attempts_count = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["student", "skill"]
