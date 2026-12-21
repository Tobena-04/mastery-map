import json
from django.test import TestCase, Client
from practice.models import Student, Skill, Question, Mastery


class APITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.skill = Skill.objects.create(name="Addition")
        self.question = Question.objects.create(
            skill=self.skill, prompt="What is 1 + 1", answer="2", difficulty=1
        )

    def _create_student(self, name="Alex"):
        r = self.client.post(
            "/api/students/",
            data=json.dumps({"name": name}),
            content_type="application/json"
        )

        self.assertEqual(r.status_code, 201)
        return r.json()["id"]

    def test_health(self):
        r = self.client.get("/health/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"status": "ok"})

    def test_skills(self):
        r = self.client.get("/api/skills/")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        print(data)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["name"], "Addition")

    def test_create_student_requires_name(self):
        r = self.client.post(
            "/api/students/",
            data=json.dumps({}),
            content_type="application/json",
        )

        self.assertEqual(r.status_code, 400)

    def test_next_question_does_not_leak_answer(self):
        sid = self._create_student()
        r = self.client.get(f"/api/students/{sid}/next/")
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertNotIn("answer", body)
        self.assertEqual(body["prompt"], "What is 1 + 1")
        self.assertEqual(body["id"], self.question.id)

    def test_next_question_404_on_missing_student(self):
        r = self.client.get("/api/students/999/next/")
        self.assertEqual(r.status_code, 404)

    def test_correct_answer_updates_mastery(self):
        sid = self._create_student()
        r = self.client.post(
            f"/api/students/{sid}/attempts/",
            data=json.dumps({"question_id": self.question.id, "answer": "2"}),
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertTrue(body["is_correct"])
        self.assertGreater(body["new_mastery"], 0.0)

        mastery = Mastery.objects.get(student_id=sid, skill=self.skill)
        self.assertGreater(mastery.score, 0.0)
        self.assertEqual(mastery.attempts_count, 1)

    def test_wrong_answer_keeps_mastery_low(self):
        sid = self._create_student()
        r = self.client.post(
            f"/api/students/{sid}/attempts/",
            data=json.dumps({"question_id": self.question.id, "answer": "10"}),
            content_type="application/json",
        )
        body = r.json()
        self.assertFalse(body["is_correct"])
        self.assertEqual(body["correct_answer"], "2")
        self.assertEqual(body["new_mastery"], 0.0)

    def test_progress_returns_all_skills(self):
        Skill.objects.create(name="Logarithms")
        sid = self._create_student()
        r = self.client.get(f"/api/students/{sid}/progress/")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(len(data), 2)
        names = {row["name"] for row in data}
        self.assertEqual(names, {"Addition", "Logarithms"})
