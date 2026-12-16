from django.core.management.base import BaseCommand
from django.db import transaction
from practice.models import Skill, Question


SKILLS = {
    "Addition": [
        ("What is 2 + 3?", "5", 1),
        ("What is 7 + 8?", "15", 2),
        ("What is 14 + 27?", "41", 3),
        ("What is 138 + 245?", "383", 4),
        ("What is 1,204 + 3,796?", "5000", 5),
    ],
    "Fractions": [
        ("What is 1/2 + 1/2?", "1", 1),
        ("What is 1/4 + 1/4?", "1/2", 2),
        ("What is 2/3 + 1/6?", "5/6", 3),
        ("What is 3/4 - 1/8?", "5/8", 4),
        ("What is 5/6 + 7/12?", "17/12", 5),
    ],
    "Algebra": [
        ("Solve for x: x + 1 = 3", "2", 1),
        ("Solve for x: 2x = 10", "5", 2),
        ("Solve for x: 3x + 2 = 11", "3", 3),
        ("Solve for x: 4x - 5 = 2x + 7", "6", 4),
        ("Solve for x: 5(x - 2) = 3x + 4", "7", 5),
    ],
}


class Command(BaseCommand):
    help = "Seed the database with demo skills and questions. Safe to re-run."

    @transaction.atomic
    def handle(self, *args, **options):
        created_skills = 0
        created_questions = 0

        for skill_name, questions in SKILLS.items():
            skill, skill_created = Skill.objects.get_or_create(name=skill_name)
            if skill_created:
                created_skills += 1

            for prompt, answer, difficulty in questions:
                _, q_created = Question.objects.get_or_create(
                    skill=skill,
                    prompt=prompt,
                    defaults={"answer": answer, "difficulty": difficulty},
                )
                if q_created:
                    created_questions += 1

        self.stdout.write(self.style.SUCCESS(
            f"Seed complete. Skills created: {created_skills}. "
            f"Questions created: {created_questions} "
            f"Totals now: {Skill.objects.count()} skills, "
            f"{Question.objects.count()} questions."
        ))
