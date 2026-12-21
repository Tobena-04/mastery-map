from practice.mastery import update_mastery, target_difficulty, pick_best_question


class FakeQuestion:
    def __init__(self, id, difficulty):
        self.id = id
        self.difficulty = difficulty


def test_correct_answer_increases_mastery():
    assert update_mastery(0.2, 3, True) > 0.2


def test_wrong_answer_decreases_mastery():
    assert update_mastery(0.8, 3, False) < 0.8


def test_mastery_clamped_to_0_and_1():
    assert update_mastery(1.0, 5, True) == 1.0
    assert update_mastery(0.0, 5, False) == 0.0


def test_harder_question_moves_mastery_more():
    high = update_mastery(0.1, 5, True)
    low = update_mastery(0.1, 1, True)
    assert high > low


def test_target_difficulty_mapping():
    assert target_difficulty(0.0) == 1.0
    assert target_difficulty(0.5) == 3.0
    assert target_difficulty(1.0) == 5.0


def test_pick_best_question_picks_closest_difficulty():
    questions = [
        FakeQuestion(1, 1),
        FakeQuestion(2, 3),
        FakeQuestion(3, 5),
    ]

    chosen = pick_best_question(questions, 0.5, set())
    assert chosen.id == 2


def test_pick_best_question_avoids_recent():
    questions = [FakeQuestion(1, 3)]
    chosen = pick_best_question(questions, 0.5, {1})
    assert chosen is not None


def test_pick_best_question_handles_empty():
    assert pick_best_question([], 0.5, set()) is None