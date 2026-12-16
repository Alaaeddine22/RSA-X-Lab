"""Traces arithmétiques à partir des seuls exemples publiés du laboratoire."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from enum import StrEnum
from time import perf_counter_ns

from src.arithmetic import ArithmeticChecks, check_factor_witness
from src.execution import ExecutionStatus

MAX_STEPS = 32
DEFAULT_STEPS = 16
DEFAULT_DEADLINE_MS = 5000

DIVIDEND = 221
DIVISORS = (11, 13, 17)


class Lesson(StrEnum):
    DIVISION = "DIVISION"
    FERMAT_NEAR = "FERMAT_NEAR"
    FERMAT_WIDE = "FERMAT_WIDE"
    EUCLID_SHARED = "EUCLID_SHARED"
    EUCLID_COPRIME = "EUCLID_COPRIME"
    RSA_VECTOR = "RSA_VECTOR"


FERMAT_FACTORS = {Lesson.FERMAT_NEAR: (13, 17), Lesson.FERMAT_WIDE: (11, 23)}
EUCLID_VALUES = {Lesson.EUCLID_SHARED: (187, 143, 11), Lesson.EUCLID_COPRIME: (143, 85, 1)}


@dataclass(frozen=True, slots=True)
class LessonSpec:
    operation: str
    label: str
    bits: int
    prime_distance: int | None = None


LESSONS = {
    Lesson.DIVISION: LessonSpec(
        "Division d’essai", "Divisions annoncées de 221", DIVIDEND.bit_length()
    ),
    Lesson.FERMAT_NEAR: LessonSpec(
        "Identité de Fermat", "Facteurs proches · 13 et 17", (13 * 17).bit_length(), 4
    ),
    Lesson.FERMAT_WIDE: LessonSpec(
        "Identité de Fermat", "Facteurs espacés · 11 et 23", (11 * 23).bit_length(), 12
    ),
    Lesson.EUCLID_SHARED: LessonSpec(
        "PGCD (Euclide)", "Facteur commun · 187 et 143", (187).bit_length()
    ),
    Lesson.EUCLID_COPRIME: LessonSpec(
        "PGCD (Euclide)", "Paire copremière · 143 et 85", (143).bit_length()
    ),
    Lesson.RSA_VECTOR: LessonSpec(
        "Relations RSA", "Vecteur publié · n = 47053", (47053).bit_length(), 12
    ),
}


@dataclass(frozen=True, slots=True)
class LessonTrace:
    steps: tuple[str, ...]
    duration_ns: int
    status: ExecutionStatus
    valid: bool
    checks: ArithmeticChecks | None = None


class _StepLimit(Exception):
    """Le prochain calcul dépasserait le plafond d’étapes."""


def _division(step: Callable[[Callable[[], str]], None]) -> tuple[bool, ArithmeticChecks]:
    remainders = []
    for divisor in DIVISORS:

        def divide(divisor: int = divisor) -> str:
            quotient, remainder = divmod(DIVIDEND, divisor)
            remainders.append(remainder)
            return f"{DIVIDEND} = {divisor} × {quotient} + {remainder} (reste {remainder})"

        step(divide)
    valid = remainders == [1, 0, 0]
    divisors = tuple(d for d, r in zip(DIVISORS, remainders, strict=True) if r == 0)
    return valid, ArithmeticChecks(calculation_correct=valid, confirmed_divisors=divisors)


def _fermat(
    lesson: Lesson, step: Callable[[Callable[[], str]], None]
) -> tuple[bool, ArithmeticChecks]:
    p, q = FERMAT_FACTORS[lesson]
    a, b = (p + q) // 2, (q - p) // 2
    step(lambda: f"p = {p} et q = {q}. a = (p + q)/2 = {a}, b = (q − p)/2 = {b}.")
    matches = False

    def compare() -> str:
        nonlocal matches
        n, squares = p * q, a**2 - b**2
        matches = n == squares == (221 if lesson is Lesson.FERMAT_NEAR else 253)
        return f"|p − q| = {q - p}. p × q = {n} et {a}² − {b}² = {squares}."

    step(compare)
    expected = 221 if lesson is Lesson.FERMAT_NEAR else 253
    witness = check_factor_witness(expected, p, q)
    return matches, replace(witness, calculation_correct=matches)


def _euclid(
    lesson: Lesson, step: Callable[[Callable[[], str]], None]
) -> tuple[bool, ArithmeticChecks]:
    a, b, expected = EUCLID_VALUES[lesson]
    while b:

        def divide() -> str:
            nonlocal a, b
            quotient, remainder = divmod(a, b)
            equation = f"{a} = {b} × {quotient} + {remainder}"
            a, b = b, remainder
            return equation

        step(divide)
    valid = a == expected
    return valid, ArithmeticChecks(
        calculation_correct=valid, gcd_value=a, common_factor_absent=a == 1
    )


def _rsa(step: Callable[[Callable[[], str]], None]) -> bool:
    from src.education import load_teaching_vector, rsa_vector_example

    vector = load_teaching_vector()
    p, q = vector["p"], vector["q"]
    phi = (p - 1) * (q - 1)
    step(lambda: f"n = {p} × {q} = {p * q}. φ(n) = {phi}.")
    step(lambda: f"e × d mod φ(n) = {(vector['e'] * vector['d']) % phi}.")
    valid = False

    def verify_messages() -> str:
        nonlocal valid
        checked = rsa_vector_example()
        valid = checked.valid
        return (
            f"Le chiffrement donne {checked.ciphertext}. Le déchiffrement donne "
            f"{checked.decrypted}. Message attendu : {checked.message}."
        )

    step(verify_messages)
    return valid


def validate_lesson(lesson: Lesson, iteration_limit: int) -> None:
    if not isinstance(lesson, Lesson):
        raise ValueError("Sélectionnez un exemple fixe du laboratoire.")
    if type(iteration_limit) is not int or not 1 <= iteration_limit <= MAX_STEPS:
        raise ValueError(f"Le plafond doit être compris entre 1 et {MAX_STEPS} étapes.")


def trace_lesson(lesson: Lesson, *, iteration_limit: int) -> LessonTrace:
    validate_lesson(lesson, iteration_limit)
    rows = []

    def step(calculate: Callable[[], str]) -> None:
        if len(rows) >= iteration_limit:
            raise _StepLimit
        rows.append(calculate())

    start = perf_counter_ns()
    try:
        match lesson:
            case Lesson.DIVISION:
                valid, checks = _division(step)
            case Lesson.FERMAT_NEAR | Lesson.FERMAT_WIDE:
                valid, checks = _fermat(lesson, step)
            case Lesson.EUCLID_SHARED | Lesson.EUCLID_COPRIME:
                valid, checks = _euclid(lesson, step)
            case Lesson.RSA_VECTOR:
                valid = _rsa(step)
                checks = ArithmeticChecks(calculation_correct=valid)
    except _StepLimit:
        return LessonTrace(
            tuple(rows), perf_counter_ns() - start, ExecutionStatus.ITERATION_LIMIT, False
        )
    return LessonTrace(
        tuple(rows), perf_counter_ns() - start, ExecutionStatus.COMPLETED, valid, checks
    )
