"""Défi de calcul RSA sur des paramètres publics."""

import streamlit as st

from app.components.exercises import render_exercises
from src.challenge.generator import new_challenge
from src.challenge.validator import validate_answer
from src.rsa.keygen import GenerationLimit

st.title("Défi RSA")
st.caption("Démonstration pédagogique · exercice modulaire généré et corrigé automatiquement.")
st.info("Le défi de récupération d’une clé privée est indisponible.")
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
