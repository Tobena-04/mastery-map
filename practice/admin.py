from django.contrib import admin
from .models import Student, Skill, Question, Mastery, Attempt

# Register your models here.
admin.site.register(Student)
admin.site.register(Skill)
admin.site.register(Question)
admin.site.register(Attempt)
admin.site.register(Mastery)
