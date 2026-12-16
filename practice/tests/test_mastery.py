def test_correct_answer_increases_mastery():
    assert (0.2, 3, True) > 0.2


def test_wrong_answer_decreases_mastery():
    assert (0.8, 3, False) < 0.8
