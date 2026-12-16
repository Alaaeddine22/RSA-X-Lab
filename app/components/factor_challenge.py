"""Training on a generated catalogue key, separate from official assessment."""

from time import perf_counter_ns

import streamlit as st

from app.components.lab_session import choose_lab_key, lab_store
from src.challenge.factors import grade_factors
from src.models import Scenario

OPERATION = "Défi · proposition de facteurs"
SCOPE = "Entraînement sur clé du laboratoire"


def render_factor_challenge() -> None:
    st.subheader("Défi de décomposition · entraînement dynamique")
    key = choose_lab_key("factor_training")
    if (
        key is None
        or key.scenario is Scenario.SECURE_REFERENCE
        or key.public.modulus.bit_length() not in (16, 24)
    ):
        st.info("Générez ou sélectionnez une clé de cours de 16 ou 24 bits pour cet exercice.")
        return
    store = lab_store()
    st.caption(
        "La correction vérifie uniquement votre proposition. Le défi officiel de l’enseignant reste distinct."
    )
    st.write(f"Module à décomposer : n = {key.public.modulus}")
    with st.form(f"factor_challenge_{key.uuid}"):
        p = st.text_input("Votre premier facteur p", max_chars=8)
        q = st.text_input("Votre deuxième facteur q", max_chars=8)
        submitted = st.form_submit_button("Vérifier la décomposition proposée")
    if submitted:
        start = perf_counter_ns()
        try:
            grade = grade_factors(key.public.modulus, p, q)
        except ValueError as error:
            st.warning(str(error))
        else:
            store.record(
                OPERATION,
                perf_counter_ns() - start,
                "Proposition correcte" if grade.correct else "Proposition incorrecte",
                scope=SCOPE,
                selected=key,
                status="Réussi" if grade.correct else "Échoué",
            )
            (st.success if grade.correct else st.error)(
                "Décomposition correcte." if grade.correct else "Décomposition incorrecte."
            )
            st.write(f"Produit égal à n : {'oui' if grade.product_correct else 'non'}")
            st.write(f"Deux nombres premiers : {'oui' if grade.prime_factors else 'non'}")
            st.write(f"Facteurs distincts : {'oui' if grade.distinct else 'non'}")
    attempts = [
        row
        for row in store.observations(key)
        if row["scope"] == SCOPE and row["operation"] == OPERATION
    ]
    if attempts:
        st.metric(
            "Score de décomposition de cette clé",
            f"{sum(row['status'] == 'Réussi' for row in attempts)}/{len(attempts)}",
        )
        st.caption("Seuls les verdicts et les durées sont conservés, pas vos propositions.")
