from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("health/", views.health, name="health"),
    path("api/skills/", views.skills, name="skills"),
    path("api/students/", views.create_student, name="create_student"),
    path("api/students/<int:student_id>/next/", views.next_question, name="next_question"),
    path("api/students/<int:student_id>/attempts/", views.submit_attempt, name="attempts"),
    path("api/students/<int:student_id>/progress/", views.progress, name="progress"),
]
