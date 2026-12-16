"""Mesures bornées des opérations exécutées sur les clés du laboratoire."""

from collections.abc import Callable
from functools import partial
from random import Random
from time import perf_counter_ns

from src.config import MAX_TRIALS, REFERENCE_BITS, TOY_BITS
from src.models import BenchmarkResult, ExperimentConfig, FailureReason, Operation, Scenario
from src.rsa.decryption import decrypt_oaep, decrypt_text
from src.rsa.encryption import encrypt_oaep, encrypt_text
from src.rsa.keygen import GenerationLimit, generate_reference, generate_toy
from src.rsa.validation import audit_generated

MESSAGE = "RSA-X — essai"
DEFAULT_SCENARIOS = (Scenario.SMALL_MODULUS, Scenario.CLOSE_PRIMES, Scenario.SHARED_PRIME)
SPACING_SCENARIOS = (Scenario.CLOSE_PRIMES, Scenario.FAR_PRIMES)


def _measure[T](action: Callable[[], T]) -> tuple[T | None, int]:
    start = perf_counter_ns()
    try:
        result = action()
    except GenerationLimit:
        result = None
    return result, perf_counter_ns() - start


def _record(
    identifier: str,
    scenario: Scenario,
    operation: Operation,
    bits: int,
    distance: int | None,
    elapsed_ns: int,
    budget_ms: int,
    result: object,
) -> BenchmarkResult:
    timeout = elapsed_ns > 1_000_000 * budget_ms
    if result is None:
        failure = FailureReason.GENERATION_LIMIT
    elif timeout:
        failure = FailureReason.TIME_BUDGET
    elif result is False:
        failure = FailureReason.VALIDATION_FAILED
    else:
        failure = None
    return BenchmarkResult(
        identifier,
        scenario,
        operation,
        bits,
        distance,
        failure is None,
        elapsed_ns,
        timeout,
        failure,
    )


def _measure_crypto[Ciphertext](
    encrypt: Callable[[], Ciphertext],
    decrypt: Callable[[Ciphertext], str],
    *,
    split_crypto: bool,
) -> tuple[tuple[Operation, int, bool | None], ...]:
    if not split_crypto:
        matched, duration = _measure(lambda: decrypt(encrypt()) == MESSAGE)
        return ((Operation.ROUND_TRIP, duration, matched),)

    start = perf_counter_ns()
    ciphertext = encrypt()
    encrypted = perf_counter_ns()
    plaintext = decrypt(ciphertext)
    end = perf_counter_ns()
    matched = plaintext == MESSAGE
    return (
        (Operation.ENCRYPTION, encrypted - start, matched),
        (Operation.DECRYPTION, end - encrypted, matched),
        (Operation.ROUND_TRIP, end - start, matched),
    )


def run_benchmark(
    config: ExperimentConfig,
    *,
    split_crypto: bool = False,
    compare_spacing: bool = False,
) -> list[BenchmarkResult]:
    """Conserve le format historique pour les appelants qui ne demandent pas le détail."""
    if type(config.trials) is not int or not 1 <= config.trials <= MAX_TRIALS:
        raise ValueError(f"Le nombre de répétitions doit être compris entre 1 et {MAX_TRIALS}.")
    if type(config.audit_budget_ms) is not int or not 1 <= config.audit_budget_ms <= 5_000:
        raise ValueError("Le budget doit être compris entre 1 et 5 000 ms.")
    if type(config.seed) is not int or not 0 <= config.seed < 2**32:
        raise ValueError("La graine doit être un entier non signé de 32 bits.")

    rng = Random(config.seed)
    rows: list[BenchmarkResult] = []
    for scenario in SPACING_SCENARIOS if compare_spacing else DEFAULT_SCENARIOS:
        for bits in TOY_BITS:
            for trial in range(1, config.trials + 1):
                identifier = f"{scenario}-{bits}-{trial:02}"
                keys, generation = _measure(
                    partial(generate_toy, scenario, bits, choose=rng.randrange)
                )
                distance = abs(keys[0].private.p - keys[0].private.q) if keys is not None else None
                rows.append(
                    _record(
                        identifier,
                        scenario,
                        Operation.KEY_GENERATION,
                        bits,
                        distance,
                        generation,
                        config.audit_budget_ms,
                        keys,
                    )
                )
                if keys is None:
                    continue
                audits, duration = _measure(partial(audit_generated, keys))
                valid = audits is not None and all(
                    report.valid
                    and report.undersized
                    and report.repeated_prime == (scenario is Scenario.SHARED_PRIME)
                    and (scenario is not Scenario.CLOSE_PRIMES or report.close_primes)
                    and (scenario is not Scenario.FAR_PRIMES or not report.close_primes)
                    for report in audits
                )
                rows.append(
                    _record(
                        identifier,
                        scenario,
                        Operation.LOCAL_AUDIT,
                        bits,
                        distance,
                        duration,
                        config.audit_budget_ms,
                        valid,
                    )
                )
                primary = keys[0]
                measurements = _measure_crypto(
                    partial(encrypt_text, MESSAGE, primary.public),
                    partial(decrypt_text, key=primary),
                    split_crypto=split_crypto,
                )
                rows.extend(
                    _record(
                        identifier,
                        scenario,
                        operation,
                        bits,
                        distance,
                        duration,
                        config.audit_budget_ms,
                        matched,
                    )
                    for operation, duration, matched in measurements
                )

    if config.include_reference and not compare_spacing:
        scenario = Scenario.SECURE_REFERENCE
        for trial in range(1, config.trials + 1):
            identifier = f"{scenario}-{REFERENCE_BITS}-{trial:02}"
            key, duration = _measure(generate_reference)
            rows.append(
                _record(
                    identifier,
                    scenario,
                    Operation.KEY_GENERATION,
                    REFERENCE_BITS,
                    None,
                    duration,
                    config.audit_budget_ms,
                    key,
                )
            )
            if key is not None:
                measurements = _measure_crypto(
                    partial(encrypt_oaep, MESSAGE, key),
                    partial(decrypt_oaep, private=key),
                    split_crypto=split_crypto,
                )
                rows.extend(
                    _record(
                        identifier,
                        scenario,
                        operation,
                        REFERENCE_BITS,
                        None,
                        duration,
                        config.audit_budget_ms,
                        matched,
                    )
                    for operation, duration, matched in measurements
                )
    return rows
