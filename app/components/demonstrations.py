"""Sélection et restitution des calculs sur vecteurs fixes."""

from dataclasses import asdict

import streamlit as st

from app.components.arithmetic_verdicts import render_arithmetic_checks
from app.components.lab_session import record_observation
from src.execution import ExecutionStatus
from src.lab import run_demo
from src.lessons import DEFAULT_DEADLINE_MS, DEFAULT_STEPS, LESSONS, MAX_STEPS, Lesson

EXPLANATIONS = {
    "Division d’essai": "Un entier divise n si le reste de la division euclidienne vaut zéro. Les candidats sont annoncés dans l’exercice.",
    "Identité de Fermat": "La moyenne a et la demi-différence b des facteurs connus donnent pq = a² − b². Comparez les distances 4 et 12 dans le catalogue.",
    "PGCD (Euclide)": "À chaque division, le reste remplace le plus petit terme. Le dernier reste non nul donne le PGCD. Un facteur réutilisé relie deux produits.",
    "Relations RSA": "Le module vaut pq. Les exposants sont inverses modulo φ(n). Le vecteur contient déjà les paramètres privés.",
}


def render_demo_runner() -> None:
    st.subheader("Exécuter un exemple fixe")
    with st.form("lesson_form"):
        selected = st.selectbox(
            "Scénario pédagogique", tuple(Lesson), format_func=lambda item: LESSONS[item].label
        )
        time_slot, step_slot = st.columns(2)
        deadline = time_slot.number_input(
            "Délai du processus (ms)",
            min_value=25,
            max_value=15000,
            value=DEFAULT_DEADLINE_MS,
            step=25,
        )
        steps = step_slot.number_input(
            "Nombre maximal d’étapes",
            min_value=1,
            max_value=MAX_STEPS,
            value=DEFAULT_STEPS,
        )
        submitted = st.form_submit_button("Exécuter la démonstration", type="primary")
    if submitted:
        result = run_demo(selected, deadline_ms=deadline, iteration_limit=steps)
        st.session_state["lesson_run"] = (selected, deadline, steps, result)
        spec = LESSONS[selected]
        outcome = (
            "Vecteur conforme"
            if result.trace and result.trace.valid
            else result.error or result.status.value
        )
        if result.status in (ExecutionStatus.ITERATION_LIMIT, ExecutionStatus.DEADLINE):
            status = "Interrompu"
        else:
            status = "Réussi" if result.trace and result.trace.valid else "Échoué"
        record_observation(
            spec.operation,
            result.wall_ns,
            outcome,
            operand_bits=spec.bits,
            scope="Préréglage · processus",
            status=status,
            iterations=len(result.trace.steps) if result.trace else None,
            details={
                "steps": result.trace.steps if result.trace else (),
                "summary": outcome,
                "status": result.status.value,
                "checks": asdict(result.trace.checks)
                if result.trace and result.trace.checks
                else None,
            },
        )
    if "lesson_run" not in st.session_state:
        return
    selected, deadline, steps, result = st.session_state["lesson_run"]
    info = LESSONS[selected]
    st.markdown(f"**{info.label}**")
    st.write(EXPLANATIONS[info.operation])
    st.caption(f"Limites appliquées · délai de {deadline} ms, plafond de {steps} étapes.")
    trace = result.trace
    if trace and trace.steps:
        st.table([{"Étape": index, "Calcul": value} for index, value in enumerate(trace.steps, 1)])
        st.caption(f"Temps du calcul · {trace.duration_ns / 1000:.1f} µs.")
    if result.status is ExecutionStatus.ITERATION_LIMIT:
        st.warning("Plafond atteint. Les étapes suivantes ont été interrompues.")
    elif trace and trace.valid:
        st.success("Calcul terminé · résultat conforme au vecteur pédagogique.")
    elif trace:
        st.error("Le résultat diffère du vecteur attendu.")
    else:
        st.error(result.error)
    if trace and trace.checks is not None:
        render_arithmetic_checks(trace.checks)
    st.caption(f"Durée du processus supervisé · {result.wall_ns / 1_000_000:.1f} ms.")
