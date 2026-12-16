"""Libellés, lecture des résultats et téléchargements Streamlit."""

import json

import pandas as pd
import streamlit as st

from src.config import RESULTS
from src.models import Operation, RSAPublicKey, Scenario
from src.reporting.exporter import json_text

SCENARIOS = {
    Scenario.SMALL_MODULUS: "Petit module",
    Scenario.CLOSE_PRIMES: "Premiers proches",
    Scenario.FAR_PRIMES: "Premiers éloignés",
    Scenario.SHARED_PRIME: "Premier réutilisé",
    Scenario.SECURE_REFERENCE: "Référence OAEP",
}
OPERATIONS = {
    Operation.KEY_GENERATION: "Génération des clés",
    Operation.LOCAL_AUDIT: "Audit des paramètres",
    Operation.ENCRYPTION: "Chiffrement",
    Operation.DECRYPTION: "Déchiffrement",
    Operation.ROUND_TRIP: "Aller-retour complet",
}


def get_results(filename: str = "benchmark.json") -> pd.DataFrame:
    path = RESULTS / filename
    try:
        return pd.read_json(path, orient="records", dtype={"prime_distance": "Int64"})
    except (FileNotFoundError, ValueError):
        return pd.DataFrame()


def get_validation() -> dict:
    try:
        return json.loads((RESULTS / "validation.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return {}


def display_table(data: pd.DataFrame) -> None:
    table = data.copy()
    if "scenario" in table:
        table["scenario"] = table["scenario"].map(SCENARIOS)
    if "operation" in table:
        table["operation"] = table["operation"].map(OPERATIONS)
    st.dataframe(
        table,
        hide_index=True,
        column_config={
            "experiment_id": "Expérience",
            "scenario": "Scénario",
            "operation": "Opération",
            "modulus_bits": "Bits",
            "prime_distance": "Distance |p − q|",
            "success": "Validé",
            "elapsed_ns": "Durée (ns)",
            "timeout": "Budget dépassé",
            "failure_reason": "Motif",
        },
    )


def public_key_panel(
    public: RSAPublicKey,
    name: str,
    *,
    metadata: dict[str, str] | None = None,
) -> None:
    st.code(f"n = {public.modulus}\ne = {public.exponent}", language=None, wrap_lines=True)
    st.download_button(
        "Télécharger la clé publique",
        json_text({**public.as_dict(), **(metadata or {})}),
        f"{name}.json",
        mime="application/json",
        key=f"download_{name}",
    )


def downloads(data: pd.DataFrame, name: str) -> None:
    csv_tab, json_tab = st.columns(2)
    csv_tab.download_button(
        "Télécharger le CSV", data.to_csv(index=False), f"{name}.csv", "text/csv"
    )
    json_tab.download_button(
        "Télécharger le JSON",
        data.to_json(orient="records", indent=2),
        f"{name}.json",
        "application/json",
    )
