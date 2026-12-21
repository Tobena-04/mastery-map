# mastery-map
Simple education-tech dashboard with skills tracking

# MasteryMap

Adaptive math practice API and dashboard — a small edtech project built to explore mastery-based learning.

![dashboard](docs/dashboard.png)

## What it does

Students practice math skills at a difficulty calibrated to their current mastery. Every attempt updates a mastery score using a transparent, testable heuristic; the next question is chosen from the student's lowest-mastery skill at a difficulty near their current level.

- **Back end:** Django (Python), SQLite
- **Front end:** Django templates + vanilla JavaScript
- **Tests:** pytest + pytest-django (18 tests)
- **CI:** GitHub Actions

## Why Django (and not FastAPI)

The job posting asks for "back-end wiring, application logic, and UI." Django ships all three: ORM + migrations for the data model, views for the logic, templates for the UI, and a built-in admin for the data browser. Using Django let me spend the day on the *problem* (adaptive practice) instead of glue code. If the product grew into an API-only service, I'd evaluate FastAPI for the JSON layer while keeping Django's ORM.

## Why this project

I built this as a one-day scoped exercise to demonstrate:

- **Python + SQL:** Django ORM, migrations, `select_related` to avoid N+1 queries, raw-SQL verification of seed data
- **Back-end wiring + application logic:** six JSON endpoints, input validation, 404 handling, idempotent seeding
- **UI:** a working dashboard that exercises the API end-to-end
- **Testing + debugging:** unit tests for pure logic, integration tests for the HTTP contract
- **Edtech domain:** mastery-based practice, not just CRUD
- **Ownership:** clean commit history, CI, documented tradeoffs

## How to run it

```bash
git clone <your-repo-url>
cd mastery-map
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser   # optional, for /admin
python manage.py runserver
```


Then open:

- **Dashboard:** http://127.0.0.1:8000/
- **Admin:** http://127.0.0.1:8000/admin/

![Platform Demo](docs/demo.png)

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health/` | Health check |
| GET | `/api/skills/` | List skills |
| POST | `/api/students/` | Create a student `{"name": "..."}` |
| GET | `/api/students/<id>/next/` | Next recommended question (does **not** return the answer) |
| POST | `/api/students/<id>/attempts/` | Submit answer `{"question_id": ..., "answer": "..."}` |
| GET | `/api/students/<id>/progress/` | Mastery per skill |

## Data model

- `Student(id, name, created_at)`
- `Skill(id, name)`
- `Question(id, skill, prompt, answer, difficulty)` — difficulty 1–5
- `Attempt(id, student, question, submitted_answer, is_correct, created_at)`
- `Mastery(student, skill, score, attempts_count, updated_at)` — unique on `(student, skill)`

## Mastery algorithm

After each attempt, mastery moves toward 1.0 (correct) or 0.0 (incorrect) by a weight that scales with question difficulty:

```python
weight = 0.15 + 0.05 * (difficulty / 5)
new_score = old_score + weight * (target - old_score)
```

Next-question selection:

1. Pick the skill with the **lowest mastery** for the student.
2. Compute `target_difficulty = 1 + 4 * mastery_score`.
3. Pick the question in that skill whose difficulty is **closest** to target, avoiding the last 3 attempted questions in that skill.

This is a **transparent MVP heuristic**, not a validated psychometric model. Real adaptive systems use item-response theory (IRT) or Bayesian Knowledge Tracing (BKT). The value here is that the rule is testable, explainable, and easy to swap out.

## Testing

```bash
pytest -q
```

18 tests: 9 unit tests for the pure mastery logic, 9 integration tests for the HTTP contract (including a test that `/next` never leaks the answer).

## Design tradeoffs

| Decision | Chosen | Why | Next step |
| --- | --- | --- | --- |
| Framework | Django | Full-stack, built-in admin, fits the "UI + logic + wiring" framing | Keep Django; add DRF if the API grows |
| DB | SQLite | Zero setup for a one-day project | Postgres on Render/Fly |
| UI | Templates + vanilla JS | Fast, no build step | React/Next.js if it grows |
| CSRF | `@csrf_exempt` on POST endpoints | MVP only — dashboard has no CSRF token yet | Use `{% csrf_token %}` + `X-CSRFToken` header |
| Auth | None | Out of scope for one day | Django auth + per-student sessions |
| Mastery | Weighted target heuristic | Explainable, testable | IRT or BKT |
| Answer storage | Plain text | MVP | Hash or keep in a separate table if answers are sensitive |

## What I'd build next

- **Auth** — student login so progress persists across sessions
- **Postgres** — swap SQLite for Postgres on Render/Fly
- **Answer formats** — accept `0.5` and `1/2` as equivalent; accept LaTeX for algebra
- **Item calibration** — track per-question correctness rate and adjust difficulty
- **Spaced repetition** — re-surface older skills for review
- **Real UI** — React/Next.js front end, optionally React Native mobile app

## Structure

```
mastery-map/
├── masterymap/          # Django project settings and root URLs
├── practice/            # the single app
│   ├── models.py        # data model
│   ├── mastery.py       # pure mastery + selection logic
│   ├── views.py         # API + dashboard views
│   ├── urls.py          # URL routing
│   ├── admin.py         # admin registration
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py
│   ├── templates/practice/index.html
│   └── tests/
├── docs/                # screenshots
├── .github/workflows/   # CI
├── requirements.txt
└── pytest.ini
```