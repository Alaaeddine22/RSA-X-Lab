"""Défi de calcul RSA sur des paramètres publics."""

import streamlit as st

from app.components.blind_challenge import render_blind_challenge
from app.components.classroom_challenge import render_classroom_challenge
from app.components.exercises import render_exercises
from app.components.factor_challenge import render_factor_challenge
from app.components.scientific_challenge import render_scientific_challenge
from src.challenge.generator import new_challenge
from src.challenge.validator import validate_answer
from src.rsa.keygen import GenerationLimit

st.title("Défi RSA")
st.caption("Démonstration pédagogique · exercice modulaire généré et corrigé automatiquement.")
st.info(
    "Défi officiel de l’enseignant · en attente de l’énoncé, des données inédites et du barème. "
    "L’évaluation officielle reste indisponible. Les exercices suivants comptent pour l’entraînement."
)
st.write("Calculez le chiffré entier à partir du message et de la clé publique.")
if st.button("Nouveau défi", type="primary"):
    try:
        st.session_state["challenge"] = new_challenge()
        st.session_state.pop("challenge_answer", None)
        st.session_state.pop("challenge_revealed", None)
    except GenerationLimit as error:
        st.error(str(error))
if "challenge" not in st.session_state:
    render_exercises()
    render_classroom_challenge()
    render_scientific_challenge()
    render_factor_challenge()
    render_blind_challenge()
    st.stop()
challenge = st.session_state["challenge"]
st.code(
    f"n = {challenge.public.modulus}\ne = {challenge.public.exponent}\nM = {challenge.plaintext}",
    language=None,
)
st.latex(r"C=M^e\bmod n")
with st.form("evaluate"):
    answer = st.text_input("Votre résultat décimal", max_chars=24, key="challenge_answer")
    checked = st.form_submit_button("Vérifier")
if checked:
    if validate_answer(challenge, answer):
        st.success("Réponse correcte.")
    else:
        st.error("Résultat incorrect. Vérifiez votre calcul modulo n.")
if st.button("Révéler le résultat"):
    st.session_state["challenge_revealed"] = True
if st.session_state.get("challenge_revealed"):
    st.code(f"C = {challenge.expected_ciphertext}", language=None)

render_exercises()
render_classroom_challenge()
render_scientific_challenge()

render_factor_challenge()

render_blind_challenge()
