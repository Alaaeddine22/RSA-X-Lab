"""Entraînement scientifique et persistance des essais."""

import streamlit as st

from app.components.lab_session import lab_store
from src.challenge.science import QUESTIONS, SCIENCE_PREFIX


def render_scientific_challenge() -> None:
    st.subheader("Entraînement classique et quantique")
    question_id = st.selectbox(
        "Sujet scientifique",
        tuple(QUESTIONS),
        format_func=lambda item: QUESTIONS[item].topic,
        key="scientific_question",
    )
    question = QUESTIONS[question_id]
    store = lab_store()
    with st.form(f"science_{question_id}"):
        st.write(question.prompt)
        answer = st.radio(
            "Proposition",
            tuple(range(len(question.options))),
            index=None,
            format_func=question.options.__getitem__,
        )
        check = st.form_submit_button("Corriger la question scientifique")
    if check:
        if answer is None:
            st.warning("Sélectionnez une proposition.")
        else:
            correct = answer == question.answer
            store.record_challenge(SCIENCE_PREFIX + question_id, correct, 0)
            (st.success if correct else st.error)(
                "Réponse correcte." if correct else "Réponse incorrecte."
            )
            st.write(question.explanation)

    history = store.challenge_history(scientific=True)
    if history:
        score = sum(row["correct"] for row in history)
        st.metric("Score scientifique", f"{score}/{len(history)}")
        st.caption("Résultats d’entraînement enregistrés dans SQLite.")
