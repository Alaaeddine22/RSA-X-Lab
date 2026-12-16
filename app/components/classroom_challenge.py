"""Défis bornés sur des vecteurs de cours publics."""

import streamlit as st

from app.components.lab_session import lab_store

LEVELS = {
    "Initiation": (65, 17, 3233),
    "Intermédiaire": (42, 17, 2773),
    "Avancé": (123, 257, 11413),
}


def render_classroom_challenge() -> None:
    st.subheader("Parcours d’exponentiation modulaire")
    st.caption(
        "Trois exercices sur des vecteurs de cours publics. Le jeu de données de l’enseignant "
        "pour le défi de cryptanalyse reste indisponible."
    )
    level = st.selectbox("Difficulté", tuple(LEVELS), key="classroom_level")
    message, exponent, modulus = LEVELS[level]
    st.write(
        f"Calculez l’entier C = {message}^{exponent} mod {modulus}. "
        f"Donnez un reste compris entre 0 et {modulus - 1}."
    )
    hints = st.session_state.setdefault("classroom_hints", {})
    used = hints.get(level, 0)
    if st.button("Afficher l’indice suivant", key=f"classroom_hint_{level}", disabled=used == 2):
        used += 1
        hints[level] = used
    if used >= 1:
        st.info("Indice 1. Réduisez modulo n après chaque multiplication.")
    if used == 2:
        st.info(
            f"Indice 2. L’exposant s’écrit {exponent:b} en binaire. "
            f"Le premier carré donne {message * message % modulus} modulo {modulus}."
        )

    with st.form(f"classroom_{level}"):
        answer = st.text_input("Reste décimal", max_chars=5)
        submitted = st.form_submit_button("Valider la réponse")
    if submitted:
        if not answer.isascii() or not answer.isdecimal() or int(answer) >= modulus:
            st.warning("Saisissez un reste décimal dans l’intervalle indiqué.")
        else:
            expected = pow(message, exponent, modulus)
            correct = int(answer) == expected
            lab_store().record_challenge(level, correct, used)
            st.write("Réponse correcte." if correct else "Réponse incorrecte.")
            st.write(
                f"Correction. En réduisant les carrés et produits modulo {modulus}, "
                f"on obtient C = {expected}."
            )

    history = lab_store().challenge_history()
    if history:
        score = sum(row["correct"] for row in history)
        st.caption(
            f"Score des exercices enregistrés : {score} réponse(s) correcte(s) sur {len(history)}."
        )
        st.dataframe(
            [
                {
                    "Difficulté": row["difficulty"],
                    "Correct": bool(row["correct"]),
                    "Indices": row["hints"],
                    "Date (UTC)": row["created_at"],
                }
                for row in history
            ],
            hide_index=True,
        )
