"""Formulaire et exports des calculs arithmétiques paramétrables."""

from dataclasses import asdict
from time import perf_counter_ns

import streamlit as st

from app.components.arithmetic_verdicts import render_arithmetic_checks
from app.components.lab_session import record_observation, record_since
from src.arithmetic import (
    MAX_OPERAND,
    euclid_trace,
    fermat_identity,
    parse_candidates,
    verify_divisors,
)
from src.execution import ExecutionStatus
from src.reporting.exporter import csv_text, json_text

DIVISION = "Vérification de diviseurs"
FERMAT = "Identité de Fermat"
EUCLID = "Algorithme d’Euclide"
RESULT_KEY = "arithmetic_result"
FIELDS = {
    DIVISION: ("dynamic_dividend", "dynamic_candidates"),
    FERMAT: ("dynamic_factor_p", "dynamic_factor_q"),
    EUCLID: ("dynamic_euclid_a", "dynamic_euclid_b"),
}


def _reset_experiment() -> None:
    st.session_state.pop(RESULT_KEY, None)
    st.session_state.pop("fermat_witness_modulus", None)
    for pair in FIELDS.values():
        for field in pair:
            st.session_state.pop(field, None)


def render_arithmetic_workshop() -> None:
    st.caption(
        f"Vérification arithmétique · entiers jusqu’à {MAX_OPERAND}. "
        "Les opérandes se saisissent ici, indépendamment des clés de session."
    )
    method = st.selectbox("Calcul à effectuer", tuple(FIELDS), key="arithmetic_method")
    with st.form("arithmetic_workshop"):
        key_left, key_right = FIELDS[method]
        modulus = None
        if method == DIVISION:
            first = st.number_input(
                "Dividende", min_value=1, max_value=MAX_OPERAND, value=None, key=key_left
            )
            second = st.text_input(
                "Diviseurs candidats (séparés par des virgules)", max_chars=48, key=key_right
            )
        elif method == FERMAT:
            first = st.number_input(
                "Facteur impair p", min_value=3, max_value=MAX_OPERAND, value=None, key=key_left
            )
            second = st.number_input(
                "Facteur impair q", min_value=3, max_value=MAX_OPERAND, value=None, key=key_right
            )
            modulus = st.number_input(
                "Module à vérifier (facultatif)",
                min_value=2,
                max_value=MAX_OPERAND,
                value=None,
                key="fermat_witness_modulus",
                help="Sans module fourni, le module de l’exercice est le produit des deux opérandes.",
            )
        else:
            first = st.number_input(
                "Premier entier", min_value=0, max_value=MAX_OPERAND, value=None, key=key_left
            )
            second = st.number_input(
                "Second entier", min_value=0, max_value=MAX_OPERAND, value=None, key=key_right
            )
        run, reset = st.columns(2)
        submitted = run.form_submit_button("Vérifier le calcul", type="primary")
        reset.form_submit_button("Réinitialiser le calcul", on_click=_reset_experiment)

    if submitted:
        st.session_state.pop(RESULT_KEY, None)
        start = perf_counter_ns()
        try:
            if method == DIVISION:
                result = verify_divisors(first, parse_candidates(second))
            elif method == FERMAT:
                result = fermat_identity(first, second, modulus=modulus)
            else:
                result = euclid_trace(first, second)
        except ValueError as error:
            record_since(
                method,
                start,
                str(error),
                scope="Arithmétique interactive",
                status="Échoué",
            )
            st.error(str(error))
        else:
            elapsed = perf_counter_ns() - start
            st.session_state[RESULT_KEY] = (method, result, elapsed, first, second, modulus)
            status = "Interrompu"
            if result.status is ExecutionStatus.COMPLETED:
                status = (
                    "Réussi" if result.checks and result.checks.calculation_correct else "Échoué"
                )
            record_observation(
                method,
                elapsed,
                result.summary,
                operand_bits=result.operand_bits,
                scope="Arithmétique interactive",
                details=asdict(result),
                status=status,
                iterations=len(result.steps),
            )

    saved = st.session_state.get(RESULT_KEY)
    if saved is None or saved[0] != method:
        return
    _, result, elapsed, submitted_first, submitted_second, submitted_modulus = saved
    st.caption(
        f"Dernier calcul soumis · opérandes fournis {submitted_first} et {submitted_second}."
    )
    if method == FERMAT:
        origin = (
            f"Module fourni · {submitted_modulus}."
            if submitted_modulus is not None
            else "Module calculé par produit des opérandes."
        )
        st.caption(origin)
    if result.status is ExecutionStatus.COMPLETED:
        st.info(f"Calcul terminé · {result.summary}")
    else:
        st.warning(f"Expérience interrompue · {result.summary}")
    if result.checks is not None:
        render_arithmetic_checks(result.checks)
    steps = [{"Étape": count, "Calcul": step} for count, step in enumerate(result.steps, 1)]
    if steps:
        st.table(steps)
    st.caption(f"Calcul observé · {elapsed:,} ns · {len(steps)} étape(s).")
    export = {"operation": method, "elapsed_ns": elapsed, **asdict(result)}
    csv_records = [{"operation": method, "elapsed_ns": elapsed, **step} for step in steps] or [
        {"operation": method, "elapsed_ns": elapsed, "Étape": None, "Calcul": result.summary}
    ]
    export_csv, export_json = st.columns(2)
    export_csv.download_button(
        "Exporter les étapes (CSV)",
        csv_text(csv_records, ("operation", "elapsed_ns", "Étape", "Calcul")),
        "atelier-rsa.csv",
        mime="text/csv",
    )
    export_json.download_button(
        "Exporter le calcul (JSON)",
        json_text(export),
        "atelier-rsa.json",
        mime="application/json",
    )
