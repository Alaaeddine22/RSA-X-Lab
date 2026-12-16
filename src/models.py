"""Contrats immuables partagés entre le moteur et l'interface."""

from dataclasses import dataclass, field
from enum import StrEnum


class Scenario(StrEnum):
    SMALL_MODULUS = "SMALL_MODULUS"
    CLOSE_PRIMES = "CLOSE_PRIMES"
    FAR_PRIMES = "FAR_PRIMES"
    SHARED_PRIME = "SHARED_PRIME"
    SECURE_REFERENCE = "SECURE_REFERENCE"


class Operation(StrEnum):
    KEY_GENERATION = "KEY_GENERATION"
    LOCAL_AUDIT = "LOCAL_AUDIT"
    ENCRYPTION = "ENCRYPTION"
    DECRYPTION = "DECRYPTION"
    ROUND_TRIP = "ROUND_TRIP"


class FailureReason(StrEnum):
    VALIDATION_FAILED = "VALIDATION_FAILED"
    GENERATION_LIMIT = "GENERATION_LIMIT"
    TIME_BUDGET = "TIME_BUDGET"


@dataclass(frozen=True, slots=True)
class RSAPublicKey:
    modulus: int
    exponent: int

    def as_dict(self) -> dict[str, str | int]:
        return {"n": str(self.modulus), "e": self.exponent, "bits": self.modulus.bit_length()}


@dataclass(frozen=True, slots=True)
class RSAPrivateKey:
    p: int = field(repr=False)
    q: int = field(repr=False)
    exponent: int = field(repr=False)


@dataclass(frozen=True, slots=True)
class RSAKeyPair:
    public: RSAPublicKey
    private: RSAPrivateKey = field(repr=False)


@dataclass(frozen=True, slots=True)
class AuditResult:
    valid: bool
    modulus_bits: int
    undersized: bool
    close_primes: bool
    repeated_prime: bool


@dataclass(frozen=True, slots=True)
class ExperimentConfig:
    trials: int = 10
    seed: int = 314159
    include_reference: bool = True
    audit_budget_ms: int = 250


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    experiment_id: str
    scenario: Scenario
    operation: Operation
    modulus_bits: int
    prime_distance: int | None
    success: bool
    elapsed_ns: int
    timeout: bool
    failure_reason: FailureReason | None


@dataclass(frozen=True, slots=True)
class Challenge:
    public: RSAPublicKey
    plaintext: int
    expected_ciphertext: int = field(repr=False)
