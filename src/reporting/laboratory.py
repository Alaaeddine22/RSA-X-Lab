"""Exports publics des observations rattachées au catalogue."""

from src.lab_store import LaboratoryStore, SavedKey
from src.reporting.exporter import csv_text, json_text

FIELDS = (
    "experiment_id",
    "batch",
    "key_uuid",
    "key",
    "scenario",
    "bits",
    "modulus",
    "exponent",
    "operation",
    "scope",
    "elapsed_ns",
    "status",
    "iterations",
    "result",
    "created_at",
    "methodology",
    "limits",
)
METHODOLOGY = "Chronométrage monotone local du calcul ou de l’opération, en nanosecondes."
LIMITS = (
    "Clés synthétiques. Les temps varient selon la machine. Les audits utilisent des facteurs "
    "déjà détenus. Les recherches autonomes sont limitées aux clés synthétiques de 16 et 24 bits."
)


def public_report(
    store: LaboratoryStore, key: SavedKey, observation_id: int | None = None, *, batch: bool = False
) -> tuple[str, str, int]:
    keys = {entry.uuid: entry.public for entry in store.batch_keys(key.batch_id)}
    observations = store.observations() if batch else store.observations(key)
    records = []
    for row in observations:
        if row["batch"] != key.batch_id or (
            observation_id is not None and row["experiment_id"] != observation_id
        ):
            continue
        public = keys.get(row["key_uuid"])
        record = {
            **row,
            "modulus": str(public.modulus) if public else None,
            "exponent": public.exponent if public else None,
            "methodology": METHODOLOGY,
            "limits": LIMITS,
        }
        records.append({field: record[field] for field in FIELDS})
    return (
        csv_text(records, FIELDS),
        json_text({"methodology": METHODOLOGY, "limits": LIMITS, "observations": records}),
        len(records),
    )
