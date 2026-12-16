import json
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Student, Skill, Question, Attempt, Mastery
from .mastery import update_mastery, pick_best_question


def dashboard(request):
    return render(request, "practice/index.html")


def skills(request):
    data = [{"id": s.id, "name": s.name} for s in Skill.objects.all()]
    return JsonResponse(data, safe=False)


def health(request):
    return JsonResponse({"status": "ok"})


@csrf_exempt
@require_http_methods(["POST"])
def create_student(request):
    try:
        body = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid JSON"}, status=400)

    name = (body.get("name") or "").strip()
    if not name:
        return JsonResponse({"error": "name is required"}, status=400)
    if len(name) > 200:
        return JsonResponse({"error": "name too long"}, status=400)

    student, _ = Student.objects.get_or_create(name=name)
    return JsonResponse({"id": student.id, "name": student.name}, status=201)


def next_question(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    for skill in Skill.objects.all():
        Mastery.objects.get_or_create(student=student, skill=skill, defaults={"score": 0.0})

    lowest = (
        Mastery.objects.filter(student=student).select_related("skill")
        .order_by("score", "attempts_count").first()
    )
    if lowest is None:
        return JsonResponse({"error": "no skills available"}, status=404)

    skill = lowest.skill

    recent_ids = set(
        Attempt.objects.filter(student=student, question__skill=skill)
        .order_by("-created_at").values_list("question_id", flat=True)[:3]
    )

    question = pick_best_question(
        skill.question.all(),
        lowest.score,
        recent_ids,
    )
    if question is None:
        return JsonResponse({"error": "no questions for skill"}, status=404)

    return JsonResponse({
        "id": question.id,
        "skill": skill.name,
        "prompt": question.prompt,
        "difficulty": question.difficulty,
    })


@csrf_exempt
@require_http_methods(["POST"])
def submit_attempt(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    try:
        body = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid JSON"}, status=400)

    question_id = body.get("question_id")
    submitted = (body.get("answer") or "").strip()

    if not question_id:
        return JsonResponse({"error": "question_id is required"}, status=400)
    if not submitted:
        return JsonResponse({"error": "answer is required"}, status=400)

    question = get_object_or_404(Question, id=question_id)

    is_correct = _normalize(submitted) == _normalize(question.answer)

    mastery, _ = Mastery.objects.get_or_create(
        student=student, skill=question.skill, defaults={"score": 0.0}
    )
    new_score = update_mastery(mastery.score, is_correct, question.difficulty)
    mastery.score = new_score
    mastery.attempts_count += 1
    mastery.save()

    Attempt.objects.create(
        student=student,
        question=question,
        submitted_answer=submitted,
        is_correct=is_correct,
    )

    return JsonResponse({
        "is_correct": is_correct,
        "correct_answer": question.answer,
        "new_mastery": round(new_score, 4),
        "skill": question.skill.name,
    })


def _normalize(s: str) -> str:
    return s.strip().lower().replace(",", "")


def progress(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    for skill in Skill.objects.all():
        Mastery.objects.get_or_create(student=student, skill=skill, defaults={"score": 0.0})

        rows = (
            Mastery.objects.filter(student=student)
            .select_related("skill").order_by("-score")
        )
        data = [
            {
                "skill_id": m.skill_id,
                "name": m.skill.name,
                "score": round(m.score, 4),
                "attempts_count": m.attempts_count,
            }
            for m in rows
        ]
        print(data)
        return JsonResponse(data, safe=False)
