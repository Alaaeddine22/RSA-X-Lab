"""Les quatre méthodes et les seules observations effectivement disponibles."""

import pandas as pd
import streamlit as st

from app.components.lab_session import lab_store
from app.components.quantum_results import STATUS_LABELS, render_experiment
from app.components.shared import get_results
from src.config import ROOT
from src.quantum.metrics import analyze_cycle_period, modular_factors
from src.quantum.models import REFERENCES

CLASSICAL = ("Division d’essai", "Identité de Fermat", "PGCD (Euclide)")
METHODS = {
    CLASSICAL[0]: (
        "Vérifier si un candidat donné divise un entier de cours.",
        "La division euclidienne produit un quotient et un reste. Un reste nul valide le candidat.",
        "Candidats explicites et vérifications courtes sur de petits opérandes.",
        "Les trois candidats de 221 sont fournis. Le reste non nul sert de témoin. "
        "Pour une clé de cours de 16 ou 24 bits, utilisez la recherche bornée dans Clé du laboratoire.",
    ),
    CLASSICAL[1]: (
        "Vérifier une différence de carrés avec des facteurs impairs déjà connus.",
        "La moyenne et la demi-différence des facteurs donnent deux carrés dont la différence vaut leur produit.",
        "Des facteurs proches ont une petite demi-différence.",
        "Les facteurs sont fournis. La durée porte sur le calcul de l’identité. "
        "La recherche bornée sur le module public existe séparément dans Clé du laboratoire.",
    ),
    CLASSICAL[2]: (
        "Calculer un PGCD et interpréter le partage sur deux paires de cours.",
        "Chaque division euclidienne remplace les opérandes par le diviseur et le reste. "
        "Le dernier reste non nul est le PGCD.",
        "Comparer un témoin copremier et une paire connue avec un facteur commun.",
        "L’exécution traite les exercices de cours. La recherche par PGCD utilise séparément les deux modules du lot pédagogique.",
    ),
    "Shor": (
        "Observer les pics de phase d’un cycle pédagogique déjà défini.",
        "Des déplacements contrôlés et la Fourier inverse rendent les phases visibles à la mesure.",
        "Des cycles courts et des pics bien représentés sur le registre de six bits.",
        "Aer simule sur CPU. Les périodes et facteurs sont fournis au modèle. "
        "Le mode modulaire séparé utilise uniquement N et la base 2 sur les exemples 15 et 21.",
    ),
}


def archived_methods() -> pd.DataFrame:
    data = get_results("demonstrations.json")
    return data if data.empty else data.loc[data["operation"].isin(CLASSICAL)]


def render_method_notes() -> None:
    method = st.selectbox("Méthode étudiée", tuple(METHODS), key="scientific_method")
    objective, principle, conditions, limits = METHODS[method]
    for label, explanation in (
        ("Objectif", objective),
        ("Principe", principle),
        ("Conditions favorables", conditions),
        ("Interprétation et limites", limits),
    ):
        st.markdown(f"**{label}** · {explanation}")
    if method == "Shor":
        st.page_link(ROOT / "app/pages/07_Quantum_Lab.py", label="Ouvrir le Laboratoire quantique")
        experiments = lab_store().quantum_experiments()
        if experiments:
            st.caption(
                "Dernière simulation sauvegardée. Le circuit est disponible dans le laboratoire."
            )
            render_experiment(experiments[0])
        else:
            st.info("Aucune mesure Aer dans le catalogue local.")
        return

    data = archived_methods()
    if data.empty:
        st.info("Collecte arithmétique indisponible.")
        return
    summary = data.loc[data["operation"] == method].set_index("experiment_id")
    if summary.empty:
        st.info("Aucune observation archivée pour cette méthode.")
        return
    item = st.selectbox(
        "Observation arithmétique",
        tuple(summary.index),
        format_func=lambda key: f"{key} · {summary.loc[key, 'scenario']}",
        key="method_archived_case",
    )
    row = summary.loc[item]
    verdict = "validée" if row["success"] else "non validée"
    steps = str(int(row["iterations"])) if pd.notna(row["iterations"]) else "indisponibles"
    elapsed = f"{row['elapsed_ns']:,.0f} ns" if pd.notna(row["elapsed_ns"]) else "indisponible"
    st.write(
        f"{row['scenario']} · scénario de {row['modulus_bits']} bits · "
        f"{row['status']} · observation {verdict}."
    )
    st.caption(
        f"Source · demonstrations.json · étapes observées {steps} · "
        f"durée calcul {elapsed} · plafond {row['iteration_limit']} étapes · délai {row['deadline_ms']} ms."
    )


def render_method_comparison() -> None:
    st.subheader("Comparaison des expériences par méthode")
    st.caption(
        "Les deux tableaux présentent des expériences de nature différente. "
        "Chaque durée décrit le travail indiqué par sa source. Les nouvelles recherches sur clés pédagogiques sont dans les mesures du catalogue."
    )
    arithmetic, quantum = st.tabs(["Vérifications arithmétiques", "Simulation quantique"])
    with arithmetic:
        data = archived_methods()
        if not data.empty:
            table = data.assign(result=data["success"].map({True: "Validé", False: "Non validé"}))
            st.dataframe(
                table.rename(
                    columns={
                        "operation": "Méthode",
                        "scenario": "Paramètres de cours",
                        "modulus_bits": "Bits du scénario",
                        "iterations": "Étapes observées",
                        "elapsed_ns": "Calcul (ns)",
                        "wall_ns": "Processus (ns)",
                        "status": "Statut",
                        "result": "Résultat",
                        "deadline_ms": "Délai (ms)",
                        "iteration_limit": "Plafond d’étapes",
                    }
                )[
                    [
                        "Méthode",
                        "Paramètres de cours",
                        "Bits du scénario",
                        "Étapes observées",
                        "Calcul (ns)",
                        "Processus (ns)",
                        "Résultat",
                        "Statut",
                        "Délai (ms)",
                        "Plafond d’étapes",
                    ]
                ],
                hide_index=True,
            )
            st.caption(
                f"Source · demonstrations.json · {len(data)} observations des trois méthodes."
            )
        else:
            st.info("Aucune observation des trois méthodes dans la collecte archivée.")
    with quantum:
        rows = []
        for item in lab_store().quantum_experiments():
            example = item.config.example
            analysis = analyze_cycle_period(item.result.counts)
            estimate = analysis.estimate
            agreement = analysis.matches_encoded(example) if not item.config.modular else None
            computed = modular_factors(example, item.result.counts) if item.config.modular else None
            rows.append(
                {
                    "Méthode": "Shor · phase modulaire"
                    if item.config.modular
                    else "Shor · cycle connu",
                    "Exemple": str(example),
                    "Bits du scénario": int(example).bit_length(),
                    "Qubits": item.qubits,
                    "Mesures": sum(item.result.counts.values()),
                    "Mesures demandées": item.config.shots,
                    "Période encodée": None if item.config.modular else REFERENCES[example].period,
                    "Facteurs calculés": str(computed) if computed else None,
                    "Période estimée": estimate.period if estimate else None,
                    "Aer sur CPU (ns)": item.result.elapsed_ns,
                    "Processus (ns)": item.result.wall_ns,
                    "Délai (ms)": item.config.deadline_ms,
                    "Statut": STATUS_LABELS[item.result.status],
                    "Résultat": (
                        "Facteurs calculés"
                        if computed
                        else "Estimation conforme"
                        if agreement is True
                        else "Estimation différente"
                        if agreement is False
                        else analysis.status.value
                    ),
                }
            )
        if rows:
            st.dataframe(rows, hide_index=True)
            st.caption(
                f"Source · SQLite local · {len(rows)} tentatives Aer. La durée du processus "
                "comprend le démarrage. Aucun compte d’itérations comparable n’est disponible."
            )
        else:
            st.info(
                "Lancez une simulation du Laboratoire quantique pour obtenir des mesures locales."
            )
