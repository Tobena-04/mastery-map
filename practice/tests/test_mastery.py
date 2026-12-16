from practice.mastery import update_mastery


def test_correct_answer_increases_mastery():
    assert update_mastery(0.2, 3, True) > 0.2


def test_wrong_answer_decreases_mastery():
    assert update_mastery(0.8, 3, False) < 0.8
