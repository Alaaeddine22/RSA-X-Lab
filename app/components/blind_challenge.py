"""Unseen synthetic exercise, separate from the official classroom dataset."""

from dataclasses import asdict

import streamlit as st

from app.components.lab_session import lab_store
from app.components.shared import SCENARIOS
from src.models import Scenario
from src.reporting.exporter import json_text
from src.rsa.keygen import GenerationLimit


def render_blind_challenge() -> None:
    st.subheader("Challenge inédit · faiblesse non annoncée")
    st.caption(
        "Entraînement local : un module synthétique de 16 bits, un second module public et un "
        "chiffré entier. Le scénario n’est révélé qu’après une réponse entièrement correcte. "
        "Ce jeu généré n’est pas le sujet officiel de l’enseignant."
    )
    store = lab_store()
    if st.button("Générer un challenge inédit", key="blind_new"):
        try:
            case = store.new_blind_case()
        except GenerationLimit as error:
            st.error(str(error))
        else:
            st.session_state["blind_choice"] = case.id
    cases = {case.id: case for case in store.blind_cases()}
    if not cases:
        st.info("Générez un challenge pour commencer.")
        return
    current = st.session_state.get("blind_choice")
    if current not in cases:
        st.session_state["blind_choice"] = next(iter(cases))
    selected = st.selectbox(
        "Challenge enregistré",
        tuple(cases),
        key="blind_choice",
    )
    case = cases[selected]
    st.code(f"n = {case.n}\ne = {case.e}\nC = {case.ciphertext}\nn₂ = {case.peer_n}", language=None)
    st.caption(
        "Le second module peut ou non partager un facteur avec n. Les deux sont générés dans le laboratoire."
    )
    with st.form(f"blind_answer_{case.id}"):
        p = st.text_input("Facteur p", max_chars=5)
        q = st.text_input("Facteur q", max_chars=5)
        phi = st.text_input("Totient φ(n)", max_chars=5)
        d = st.text_input("Exposant privé d", max_chars=5)
        message = st.text_input("Message entier M", max_chars=5)
        check = st.form_submit_button("Corriger le challenge inédit")
    if check:
        try:
            grade = store.submit_blind(case.id, (p, q, phi, d, message))
        except ValueError as error:
            st.warning(str(error))
        else:
            (st.success if all(grade.values()) else st.error)(
                "Challenge résolu !"
                if all(grade.values())
                else "Certaines réponses sont incorrectes."
            )
            for name, correct in grade.items():
                st.write(f"{name.capitalize()} : {'correct' if correct else 'incorrect'}")
        case = next(item for item in store.blind_cases() if item.id == selected)
    st.caption(
        f"Tentatives enregistrées : {case.attempts} · {'Résolu' if case.solved else 'En cours'}."
    )
    if case.solved:
        scenario = store.solved_blind_scenario(case.id)
        st.success(f"Scénario révélé : {SCENARIOS[Scenario(scenario)]}.")
    cases = store.blind_cases()
    st.metric("Challenges inédits résolus", f"{sum(item.solved for item in cases)}/{len(cases)}")
    st.download_button(
        "Exporter les résultats publics des challenges",
        json_text([asdict(item) for item in cases]),
        file_name="challenges-inédits.json",
        mime="application/json",
    )
