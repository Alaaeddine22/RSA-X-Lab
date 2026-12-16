"""Contrats des deux exemples et des relevés du simulateur."""

from dataclasses import dataclass
from enum import StrEnum

from src.execution import ExecutionStatus

PHASE_QUBITS = 6
MIN_SHOTS = 128
MAX_SHOTS = 2048
MAX_DEADLINE_MS = 20_000
SIMULATOR_SEED = 202610
SIMULATOR_MEMORY_MB = 64


class Example(StrEnum):
    FIFTEEN = "15"
    TWENTY_ONE = "21"


@dataclass(frozen=True, slots=True)
class Reference:
    modulus: int
    period: int
    factors: tuple[int, int]

    @property
    def orbit_qubits(self) -> int:
        return (self.period - 1).bit_length()

    @property
    def qubits(self) -> int:
        return PHASE_QUBITS + self.orbit_qubits


REFERENCES = {
    Example.FIFTEEN: Reference(15, 4, (3, 5)),
    Example.TWENTY_ONE: Reference(21, 6, (3, 7)),
}


@dataclass(frozen=True, slots=True)
class SimulationConfig:
    example: Example
    shots: int = 512
    deadline_ms: int = MAX_DEADLINE_MS
    modular: bool = False

    @property
    def qubits(self) -> int:
        return (
            PHASE_QUBITS + int(self.example).bit_length()
            if self.modular
            else REFERENCES[self.example].qubits
        )

    def __post_init__(self) -> None:
        if type(self.modular) is not bool:
            raise ValueError("Mode quantique invalide.")
        if not isinstance(self.example, Example):
            raise ValueError("Choisissez un exemple du catalogue quantique.")
        if type(self.shots) is not int or not MIN_SHOTS <= self.shots <= MAX_SHOTS:
            raise ValueError(
                f"Le nombre de mesures doit être compris entre {MIN_SHOTS} et {MAX_SHOTS}."
            )
        if type(self.deadline_ms) is not int or not 1 <= self.deadline_ms <= MAX_DEADLINE_MS:
            raise ValueError(f"Le délai doit être compris entre 1 et {MAX_DEADLINE_MS} ms.")


@dataclass(frozen=True, slots=True)
class SimulationResult:
    status: ExecutionStatus
    counts: dict[str, int]
    wall_ns: int
    elapsed_ns: int | None = None
    cpu_ns: int | None = None
    error: str = ""


@dataclass(frozen=True, slots=True)
class SavedExperiment:
    uuid: str
    created_at: str
    config: SimulationConfig
    qubits: int
    backend: dict[str, str | int]
    result: SimulationResult
