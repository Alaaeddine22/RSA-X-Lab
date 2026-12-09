"""Questions et corrections pour les exemples fixes du cours."""

from dataclasses import dataclass

from src.lessons import Lesson


@dataclass(frozen=True, slots=True)
class Exercise:
    prompt: str
    answer: int
    correction: str
    lesson: Lesson


EXERCISES = (
    Exercise("Quel est le reste de 221 divisé par 11 ?", 1, "221 = 11 × 20 + 1.", Lesson.DIVISION),
    Exercise(
        "Avec p = 11 et q = 23, quelle est la demi-différence des facteurs ?",
        6,
        "(23 − 11) / 2 = 6. On vérifie 253 = 17² − 6².",
        Lesson.FERMAT_WIDE,
    ),
    Exercise(
        "Les nombres du cours sont 143 et 85. Quel est leur PGCD ?",
        1,
        "Le dernier reste non nul de la trace d’Euclide vaut 1.",
        Lesson.EUCLID_COPRIME,
    ),
    Exercise(
        "Avec p = 211 et q = 223, quelle est la valeur de φ(n) ?",
        46620,
        "φ(n) = (211 − 1)(223 − 1) = 46620.",
        Lesson.RSA_VECTOR,
    ),
)


def grade(exercise: Exercise, raw: str) -> bool:
    answer = raw.strip()
    return (
        0 < len(answer) <= 8
        and answer.isascii()
        and answer.isdecimal()
        and int(answer) == exercise.answer
    )
