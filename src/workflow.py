"""Progress and provenance of a saved teaching experiment."""

from dataclasses import dataclass

from src.lab_store import LaboratoryStore, SavedKey
from src.models import Scenario

SEARCH_SCOPE = "Recherche pédagogique · processus"


@dataclass(frozen=True, slots=True)
class Workflow:
    eligible: bool
    message_count: int
    audited: bool
    factor_id: int | None
    factors_found: bool
    validated: bool
    message_validated: bool


def latest_search(store: LaboratoryStore, key: SavedKey) -> tuple[int, dict] | None:
    for row in reversed(store.observations(key)):
        if row["key_uuid"] == key.uuid and row["scope"] == SEARCH_SCOPE:
            result = store.experiment_result(key, row["experiment_id"], "factor_search")
            if result is not None:
                return row["experiment_id"], result
    return None


def matches_source(validation: dict | None, source: tuple[int, dict] | None) -> bool:
    """Do not silently attribute old or legacy results to a newer experiment."""
    if not validation or source is None or not source[1].get("factors"):
        return False
    return validation.get("factor_observation_id") == source[0] and [
        validation.get("p"),
        validation.get("q"),
    ] == list(source[1]["factors"])


def progress(store: LaboratoryStore, key: SavedKey) -> Workflow:
    source = latest_search(store, key)
    audit = store.result(key, "audit")
    validation = store.result(key, "classroom_validation")
    messages = store.message_versions(key)
    validated = bool(matches_source(validation, source) and validation.get("valid"))
    return Workflow(
        key.scenario is not Scenario.SECURE_REFERENCE
        and key.public.modulus.bit_length() in (16, 24),
        len(messages),
        bool(audit and audit.get("valid")),
        source[0] if source else None,
        bool(source and source[1].get("factors")),
        validated,
        bool(
            validated
            and validation.get("message_id") in messages
            and validation.get("decoded_text") is not None
            and validation.get("message_matches") is not False
        ),
    )
