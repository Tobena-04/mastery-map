from django.contrib import admin
from .models import Student, Skill, Question, Mastery

# Register your models here.
admin.site.register(Student)
admin.site.register(Skill)
admin.site.register(Question)
admin.site.register(Mastery)
