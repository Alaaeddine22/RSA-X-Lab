"""Présentation et exports des mesures du simulateur CPU."""

import pandas as pd
import plotly.express as px
import streamlit as st

from app.components.lab_session import lab_store
from src.execution import ExecutionStatus
from src.quantum.export import quantum_exports
from src.quantum.metrics import (
    MIN_PEAK_MASS,
    analyze_cycle_period,
    modular_factors,
    peak_mass,
    phase_buckets,
    reference_congruence,
    reference_factors_match,
)
from src.quantum.models import REFERENCES, SavedExperiment

STATUS_LABELS = {
    ExecutionStatus.COMPLETED: "Terminé",
    ExecutionStatus.DEADLINE: "Délai dépassé",
    ExecutionStatus.ERROR: "Échec",
}


def experiment_label(experiment: SavedExperiment) -> str:
    return (
        f"N = {experiment.config.example} · {'modulaire' if experiment.config.modular else 'cycle fourni'} · {experiment.config.shots} mesures · "
        f"{STATUS_LABELS[experiment.result.status]} · {experiment.created_at} · {experiment.uuid[:8]}"
    )


def distribution_chart(experiment: SavedExperiment) -> None:
    observed = experiment.result.counts
    if not observed:
        return
    reference = phase_buckets(experiment.config.example)
    shots = experiment.config.shots
    data = [
        {
            "bits": bits,
            "count": count,
            "probability": count / shots,
            "zone": "Voisinage d’un pic de référence" if bits in reference else "Autres cases",
        }
        for bits, count in sorted(observed.items())
    ]
    figure = px.bar(
        data,
        x="bits",
        y="count",
        color="zone",
        hover_data=["probability"],
        labels={
            "bits": "Registre de phase (bits)",
            "count": "Nombre de mesures",
            "probability": "Probabilité observée",
            "zone": "Position",
        },
        title="Répartition des mesures du registre de phase",
        template="plotly_dark",
        color_discrete_map={
            "Voisinage d’un pic de référence": "#38BDF8",
            "Autres cases": "#F59E0B",
        },
    )
    figure.update_xaxes(type="category")
    st.plotly_chart(figure, theme=None)
    st.caption(
        f"Source · Aer local, {shots} mesures pour l’expérience {experiment.uuid[:8]}. "
        "La probabilité observée est le comptage divisé par le nombre de mesures. "
        "Les cases de référence sont des repères de cours ; en mode modulaire elles ne construisent pas le circuit."
    )


def render_experiment(experiment: SavedExperiment) -> None:
    result = experiment.result
    st.markdown(f"**{experiment_label(experiment)}**")
    st.caption(f"UUID {experiment.uuid} · Date UTC · {experiment.backend['backend']}.")
    duration, qubits, shots = st.columns(3)
    duration.metric(
        "Simulation (ms)",
        f"{result.elapsed_ns / 1_000_000:.2f}" if result.elapsed_ns is not None else "—",
    )
    qubits.metric("Qubits", experiment.qubits)
    shots.metric("Mesures obtenues", f"{sum(result.counts.values())} / {experiment.config.shots}")
    cpu = f"{result.cpu_ns / 1_000_000:.2f} ms" if result.cpu_ns is not None else "indisponible"
    st.caption(
        f"Processus {result.wall_ns / 1_000_000:.1f} ms · CPU {cpu} · "
        f"Vecteur d’état brut estimé à {16 << experiment.qubits:,} octets, "
        "hors surcoûts et sans mesure de mémoire résidente."
    )
    if result.error:
        st.error(result.error)
    mass = peak_mass(experiment.config.example, result.counts)
    if mass is not None:
        text = (
            f"{mass:.1%} des mesures dans les cases de référence. "
            f"Seuil de validation de la démonstration {MIN_PEAK_MASS:.0%}."
        )
        st.caption(text)
        example = experiment.config.example
        reference = REFERENCES[example]
        analysis = analyze_cycle_period(result.counts)
        estimate = analysis.estimate
        st.caption(
            "Mode modulaire · aucun cycle fourni."
            if experiment.config.modular
            else f"Période encodée dans le circuit · {reference.period}."
        )
        if estimate:
            st.write(
                f"Période estimée sur les mesures · {estimate.period} "
                f"({estimate.hits}/{estimate.shots} tirages dans la grille retenue)."
            )
            if experiment.config.modular:
                factors = modular_factors(example, result.counts)
                if factors:
                    st.success(
                        f"Facteurs calculés sur les mesures : {factors[0]} et {factors[1]} (produit = {int(example)})."
                    )
                else:
                    st.warning("Pas de décomposition valide à partir de cette estimation.")
            elif analysis.matches_encoded(example):
                st.success("Estimation conforme à la période encodée.")
            else:
                st.warning("Estimation différente de la période encodée.")
        else:
            st.warning(f"Période estimée · indéterminée ({analysis.status}).")
        p, q = reference.factors
        product = "vérifié" if reference_factors_match(example) else "incohérent"
        congruence = "vérifiée" if reference_congruence(example)[1] == 0 else "incohérente"
        st.caption(
            f"Facteurs de référence · {p} et {q}. Produit {product}. Congruence de référence {congruence}."
        )
        distribution_chart(experiment)


def render_quantum_exports(experiments: list[SavedExperiment], *, key: str) -> None:
    csv_data, json_data = quantum_exports(experiments)
    left, right = st.columns(2)
    left.download_button(
        "Exporter les simulations (CSV)",
        csv_data,
        "quantum-lab.csv",
        "text/csv",
        key=f"{key}_csv",
    )
    right.download_button(
        "Exporter les simulations (JSON)",
        json_data,
        "quantum-lab.json",
        "application/json",
        key=f"{key}_json",
    )


def render_quantum_measures() -> None:
    st.subheader("Quantum Lab · Simulation CPU")
    experiments = lab_store().quantum_experiments()
    if not experiments:
        st.info("Les résultats apparaissent ici après une simulation du Laboratoire quantique.")
        return
    rows = []
    for experiment in experiments:
        result = experiment.result
        if result.elapsed_ns is not None:
            rows.append(
                {
                    "example": str(experiment.config.example),
                    "shots": experiment.config.shots,
                    "qubits": experiment.qubits,
                    "ms": result.elapsed_ns / 1_000_000,
                    "cpu_ms": result.cpu_ns / 1_000_000,
                }
            )
    if rows:
        chart = px.scatter(
            pd.DataFrame(rows),
            x="shots",
            y="ms",
            color="example",
            symbol="qubits",
            hover_data=["cpu_ms"],
            labels={
                "shots": "Mesures demandées",
                "ms": "Simulation (ms)",
                "example": "Exemple public",
                "qubits": "Qubits",
                "cpu_ms": "Temps CPU (ms)",
            },
            title="Durée locale selon le nombre de mesures",
            template="plotly_dark",
        )
        st.plotly_chart(chart, theme=None)
        st.caption(
            f"Source · SQLite local, {len(rows)} exécutions chronométrées. "
            "La durée dépend du poste et du simulateur CPU. Le survol affiche le temps CPU mesuré."
        )
    completed = len(rows)
    validated = sum(
        (
            bool(modular_factors(item.config.example, item.result.counts))
            if item.config.modular
            else analyze_cycle_period(item.result.counts).matches_encoded(item.config.example)
            is True
        )
        for item in experiments
    )
    st.metric("Validation des démonstrations", f"{validated}/{len(experiments)}")
    st.caption(
        f"Dénominateur · {len(experiments)} tentatives enregistrées, dont {completed} terminées. "
        "Numérateur · estimations conformes des cycles connus ou facteurs calculés en mode modulaire."
    )
    with_counts = [item for item in experiments if item.result.counts]
    if with_counts:
        item = st.selectbox(
            "Distribution d’une simulation",
            with_counts,
            format_func=experiment_label,
            key="quantum_measures_distribution",
        )
        distribution_chart(item)
    render_quantum_exports(experiments, key="quantum_measures")
