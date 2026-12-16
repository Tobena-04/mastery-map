from django.db import models


class Student(models.Model):
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)


class Skill(models.Model):
    name = models.CharField(max_length=200, unique=True)


class Question(models.Model):
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="questions")
    prompt = models.TextField()
    answer = models.CharField(max_length=200)
    difficulty = models.PositiveSmallIntegerField()


class Attempt(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="attempts")
    questions = models.ForeignKey(Question, on_delete=models.CASCADE)
    submitted_answer = models.CharField(max_length=200)
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)


class Mastery(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="mastery")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    score = models.FloatField(default=0.0)
    attempts_count = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["student", "skill"]
