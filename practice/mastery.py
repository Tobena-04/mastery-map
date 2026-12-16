def update_mastery(old_score: float, difficulty: int, correct: bool) -> int:
    weight = 0.15 + difficulty/100
    target = 1.0 if correct else 0.0
    new_score = old_score + weight * (target - old_score)
    return max(0.0, min(1.0, new_score))
