def update_mastery(old_score: float, difficulty: int, correct: bool) -> int:
    weight = 0.15 + difficulty/100
    target = 1.0 if correct else 0.0
    new_score = old_score + weight * (target - old_score)
    return max(0.0, min(1.0, new_score))


def target_difficulty(mastery_score: float) -> float:
    return 1.0 + 4.0 * mastery_score


def pick_best_question(questions, mastery_score, recent_question_ids):
    questions = list(questions)
    if not questions:
        return None

    target = target_difficulty(mastery_score)
    fresh = [q for q in questions if q.id not in recent_question_ids]
    pool = fresh or questions

    pool.sort(key=lambda q: abs(q.difficulty - target))
    return pool[0]
