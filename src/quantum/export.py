"""Sérialisation des relevés publics du simulateur."""

from dataclasses import asdict

from src.quantum.metrics import (
    analyze_cycle_period,
    modular_factors,
    peak_mass,
    reference_congruence,
    reference_factors_match,
)
from src.quantum.models import REFERENCES, SavedExperiment
from src.reporting.exporter import csv_text, json_text

COLUMNS = (
    "uuid",
    "created_at",
    "example",
    "qubits",
    "modular",
    "computed_factor_p",
    "computed_factor_q",
    "shots",
    "deadline_ms",
    "seed",
    "memory_limit_mb",
    "backend",
    "qiskit_version",
    "aer_version",
    "status",
    "elapsed_ns",
    "wall_ns",
    "cpu_ns",
    "peak_mass",
    "reference_period",
    "encoded_period",
    "reference_factor_p",
    "reference_factor_q",
    "reference_product_verified",
    "reference_congruence_verified",
    "estimation_status",
    "estimation_matches_encoded",
    "estimated_period",
    "estimate_mass",
    "validated",
    "statevector_bytes",
    "error",
    "bitstring",
    "count",
    "probability",
)


def quantum_exports(experiments: list[SavedExperiment]) -> tuple[str, str]:
    observations = []
    rows = []
    for experiment in experiments:
        result = experiment.result
        mass = peak_mass(experiment.config.example, result.counts)
        example = experiment.config.example
        reference = REFERENCES[example]
        analysis = analyze_cycle_period(result.counts)
        estimate = analysis.estimate
        agreement = analysis.matches_encoded(example) if not experiment.config.modular else None
        computed = modular_factors(example, result.counts) if experiment.config.modular else None
        summary = {
            "uuid": experiment.uuid,
            "created_at": experiment.created_at,
            **asdict(experiment.config),
            **experiment.backend,
            "qubits": experiment.qubits,
            "status": result.status,
            "elapsed_ns": result.elapsed_ns,
            "wall_ns": result.wall_ns,
            "cpu_ns": result.cpu_ns,
            "peak_mass": mass,
            "reference_period": reference.period,
            "encoded_period": None if experiment.config.modular else reference.period,
            "computed_factor_p": computed[0] if computed else None,
            "computed_factor_q": computed[1] if computed else None,
            "reference_factor_p": reference.factors[0],
            "reference_factor_q": reference.factors[1],
            "reference_product_verified": reference_factors_match(example),
            "reference_congruence_verified": reference_congruence(example)[1] == 0,
            "estimation_status": analysis.status,
            "estimation_matches_encoded": agreement,
            "estimated_period": estimate.period if estimate else None,
            "estimate_mass": estimate.mass if estimate else None,
            "validated": bool(computed) if experiment.config.modular else agreement is True,
            "statevector_bytes": 16 << experiment.qubits,
            "error": result.error,
        }
        distribution = [
            {"bitstring": bits, "count": count, "probability": count / experiment.config.shots}
            for bits, count in sorted(result.counts.items())
        ]
        observations.append({**summary, "distribution": distribution})
        if distribution:
            rows.extend({**summary, **reading} for reading in distribution)
        else:
            rows.append(summary)
    return csv_text(rows, COLUMNS), json_text({"experiments": observations})
