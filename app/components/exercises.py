"""Exercices corrigés avec un score par session."""

import streamlit as st

from app.components.demonstrations import EXPLANATIONS
from src.challenge.exercises import EXERCISES, grade
from src.lessons import LESSONS


def render_exercises() -> None:
    st.subheader("Questions mathématiques")
    solved = st.session_state.setdefault("math_solved", set())
    outcomes = st.session_state.setdefault("math_outcomes", {})
    number = st.selectbox(
        "Exercice",
        range(len(EXERCISES)),
        format_func=lambda index: LESSONS[EXERCISES[index].lesson].operation,
    )
    exercise = EXERCISES[number]
    with st.form("math_question"):
        st.write(exercise.prompt)
        answer = st.text_input("Votre réponse entière", max_chars=8, key=f"math_answer_{number}")
        submitted = st.form_submit_button("Corriger l’exercice")
    if submitted:
        outcomes[number] = grade(exercise, answer)
        if outcomes[number]:
            solved.add(number)
    st.metric("Exercices résolus", f"{len(solved)} / {len(EXERCISES)}")
    if number in outcomes:
        if outcomes[number]:
            st.success("Réponse correcte.")
        else:
            st.error("Réponse incorrecte.")
        st.write(exercise.correction)
        st.caption(EXPLANATIONS[LESSONS[exercise.lesson].operation])
