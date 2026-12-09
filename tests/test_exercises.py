import pytest

from src.challenge.exercises import EXERCISES, grade


@pytest.mark.parametrize("example", EXERCISES)
def test_each_exercise_accepts_a_correct_answer(example):
    assert grade(example, f" {example.answer} ")
    assert not grade(example, str(example.answer + 1))


@pytest.mark.parametrize("invalid", ["", "-1", "1.0", "١", "9" * 60])
def test_exercises_reject_invalid_answers(invalid):
    assert not grade(EXERCISES[0], invalid)
