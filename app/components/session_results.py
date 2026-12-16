"""Mesures persistantes, comparaisons et exports du catalogue local."""

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.lab_session import (
    choose_experiment,
    choose_lab_key,
    lab_store,
    observations,
    show_key_context,
    show_public_parameters,
)
from app.components.shared import downloads


def _render_table(rows: list[dict], export_name: str) -> None:
    data = pd.DataFrame(rows).drop(columns="has_trace")
    measured = data.assign(
        duration_ms=data["elapsed_ns"] / 1_000_000,
        duration_basis=data["scope"].map(
            lambda scope: (
                "Processus supervisé" if scope.endswith("· processus") else "Opération locale"
            )
        ),
    )
    chart_slot = st.selectbox(
        "Graphique du catalogue",
        ("Durée par opération", "Durée par taille", "Étapes consignées", "Issues enregistrées"),
        key=f"chart_{export_name}",
    )
    if chart_slot == "Durée par opération":
        chart = px.box(
            measured,
            x="operation",
            y="duration_ms",
            color="duration_basis",
            points="all",
            labels={
                "operation": "Opération",
                "duration_ms": "Durée (ms)",
                "duration_basis": "Périmètre",
            },
            title=chart_slot,
            template="plotly_dark",
        )
        sample = len(measured)
        interpretation = (
            "Comparer des durées de même périmètre. Le temps du processus comprend son démarrage."
        )
    elif chart_slot == "Durée par taille":
        with_bits = measured.dropna(subset=["bits"])
        chart = px.scatter(
            with_bits,
            x="bits",
            y="duration_ms",
            color="operation",
            symbol="duration_basis",
            labels={
                "bits": "Taille du module ou de l’opérande (bits)",
                "duration_ms": "Durée (ms)",
                "operation": "Opération",
                "duration_basis": "Périmètre",
            },
            title=chart_slot,
            template="plotly_dark",
        )
        sample = len(with_bits)
        interpretation = "Comparez les points d’une même opération et d’un même périmètre. Le lot entier compte pour une mesure."
    elif chart_slot == "Étapes consignées":
        with_steps = measured.dropna(subset=["iterations"])
        chart = px.scatter(
            with_steps,
            x="experiment_id",
            y="iterations",
            color="operation",
            labels={
                "experiment_id": "Observation",
                "iterations": "Nombre d’étapes",
                "operation": "Opération",
            },
            title=chart_slot,
            template="plotly_dark",
        )
        sample = len(with_steps)
        interpretation = "Seules les traces avec un décompte mesuré sont incluses."
    else:
        counts = measured.groupby(["status", "scope"]).size().reset_index(name="count")
        chart = px.bar(
            counts,
            x="status",
            y="count",
            color="scope",
            labels={"status": "État", "count": "Nombre d’observations", "scope": "Origine"},
            title=chart_slot,
            template="plotly_dark",
        )
        sample = len(measured)
        interpretation = "Les états historiques inconnus restent non classés. Une interruption indique un délai ou un plafond atteint."
    if sample:
        st.plotly_chart(chart, theme=None)
    st.caption(f"Source : catalogue SQLite local · N = {sample} observation(s). {interpretation}")
    st.dataframe(
        data,
        hide_index=True,
        column_config={
            "experiment_id": "Observation",
            "operation": "Opération",
            "scope": "Origine",
            "batch": "Lot",
            "key": "Clé",
            "key_uuid": "UUID de la clé",
            "scenario": "Scénario",
            "bits": "Bits",
            "elapsed_ns": "Durée (ns)",
            "result": "Résultat",
            "created_at": "Date (UTC)",
        },
    )
    downloads(data, export_name)


def render_session_results() -> None:
    st.subheader("Mesures enregistrées du laboratoire")
    selected = choose_lab_key("measurements")
    rows = observations()
    keyed = [
        row for row in rows if row["batch"] is not None or row["scope"] == "Clé du laboratoire"
    ]
    if selected:
        show_key_context(selected)
        show_public_parameters(selected.public)
        experiment = choose_experiment(selected, "measurements")
        if experiment is not None:
            keyed = [row for row in keyed if row["experiment_id"] == experiment["experiment_id"]]
        elif st.checkbox("Filtrer les mesures liées à une clé sur la sélection", value=True):
            keyed = [
                row
                for row in keyed
                if row["batch"] == selected.batch_id and row["key_uuid"] in (None, selected.uuid)
            ]
    if keyed:
        _render_table(keyed, "rsa-x-lab-cles")
    else:
        st.info("Aucune opération de clé enregistrée pour cette sélection.")

    st.subheader("Exercices indépendants enregistrés")
    standalone = [
        row
        for row in rows
        if row["scope"] in ("Arithmétique interactive", "Préréglage · processus")
    ]
    if not standalone:
        st.info(
            "Les exercices ne sont pas rattachés à une clé et apparaissent ici après exécution."
        )
        return
    _render_table(standalone, "rsa-x-lab-exercices")
    traces = {row["experiment_id"]: row for row in standalone if row["has_trace"]}
    if traces:
        trace_id = st.selectbox(
            "Restaurer une trace sauvegardée",
            tuple(traces),
            index=None,
            format_func=lambda item: (
                f"N° {item} · {traces[item]['operation']} · {traces[item]['created_at']}"
            ),
        )
        if trace_id is not None and (detail := lab_store().standalone_details(trace_id)):
            st.write(detail["summary"])
            steps = detail.get("steps", [])
            if steps:
                st.table([{"Étape": index, "Calcul": step} for index, step in enumerate(steps, 1)])
