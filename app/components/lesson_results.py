"""Filtres, visualisations et exports du benchmark arithmétique."""

import plotly.express as px
import streamlit as st

from app.components.charts import COLORS
from app.components.shared import downloads, get_results


def render_lesson_results() -> None:
    st.subheader("Mesures des démonstrations mathématiques")
    st.caption(
        "Les durées portent sur les calculs à opérandes fixes. "
        "Le temps du processus et les arrêts sont consignés séparément."
    )
    data = get_results("demonstrations.json")
    if data.empty:
        st.info("La collecte des démonstrations est absente.")
        return
    filters = st.columns(3)
    selected = {}
    for column, field, label in zip(
        filters,
        ("operation", "scenario", "modulus_bits"),
        ("Opérations mathématiques", "Scénarios pédagogiques", "Tailles des opérandes"),
        strict=True,
    ):
        values = sorted(data[field].unique())
        selected[field] = column.multiselect(label, values, default=values, key=f"demo_{field}")
    filtered = data.loc[data[list(selected)].isin(selected).all(axis="columns")]
    if filtered.empty:
        st.info("Aucune démonstration ne correspond aux filtres.")
        return

    complete = filtered.loc[filtered["success"] & filtered["elapsed_ns"].notna()]
    if not complete.empty:
        chart = px.box(
            complete.assign(duration_us=complete["elapsed_ns"] / 1000),
            title="Temps de calcul des démonstrations à opérandes fixes",
            x="scenario",
            y="duration_us",
            color="operation",
            labels={
                "scenario": "Scénario",
                "duration_us": "Temps du calcul (µs)",
                "operation": "Opération",
            },
            color_discrete_sequence=COLORS,
            template="plotly_dark",
        )
        st.plotly_chart(chart, theme=None)
        st.caption(
            f"Source : demonstrations.json · N = {len(complete)} observation(s) validée(s). "
            "La dispersion concerne les exercices terminés. Les délais de démarrage et les "
            "interruptions sont relevés séparément dans le tableau."
        )
    st.dataframe(
        filtered,
        hide_index=True,
        column_config={
            "experiment_id": "Observation",
            "operation": "Opération",
            "scenario": "Scénario",
            "modulus_bits": "Bits",
            "prime_distance": "Distance |p − q|",
            "elapsed_ns": "Calcul (ns)",
            "wall_ns": "Processus (ns)",
            "iterations": "Étapes",
            "status": "État",
            "success": "Validé",
            "deadline_ms": "Délai (ms)",
            "iteration_limit": "Plafond d’étapes",
        },
    )
    downloads(filtered, "rsa-x-lab-demonstrations")
