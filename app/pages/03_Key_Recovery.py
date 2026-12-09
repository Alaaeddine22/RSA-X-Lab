"""Lecture des relations de la clé détenue et du chiffrement de session."""

import streamlit as st

from src.education import rsa_vector_example
from src.models import Scenario

st.title("Calculs RSA")
st.caption(
    "Démonstration pédagogique · relations RSA avec des facteurs et un exposant privés connus."
)
st.info("La récupération de clé privée depuis des paramètres publics est indisponible.")
st.caption(
    "Le vecteur fournit p, q et d. La vérification compare leur produit, l’inverse modulaire et les messages attendus."
)
st.latex(r"\varphi(n)=(p-1)(q-1),\qquad ed\equiv1\pmod{\varphi(n)}")
st.latex(r"C=M^e\bmod n,\qquad M=C^d\bmod n")
with st.expander("Vérifier le vecteur pédagogique publié"):
    result = rsa_vector_example()
    key = result.pair
    st.latex(rf"{key.public.modulus}={key.private.p}\cdot{key.private.q}")
    st.latex(
        rf"\varphi(n)={result.totient},\quad {key.public.exponent}\cdot"
        rf"{key.private.exponent}\equiv1\pmod{{{result.totient}}}"
    )
    st.latex(rf"M={result.message},\quad C={result.ciphertext},\quad M'={result.decrypted}")
    if result.valid:
        st.success(f"Relations vérifiées. Chiffré de référence : {result.expected_ciphertext}.")
    else:
        st.error("Le calcul diffère du vecteur publié.")

generated = st.session_state.get("generated")
if generated is None or generated[0] is Scenario.SECURE_REFERENCE:
    st.info("Générez une clé pédagogique pour examiner ses calculs.")
    st.page_link("pages/01_RSA_Generator.py", label="Ouvrir le générateur")
    st.stop()

_, keys = generated
pair = keys[0]
st.code(f"n = {pair.public.modulus}\ne = {pair.public.exponent}", language=None, wrap_lines=True)
if st.checkbox("Vérifier les paramètres privés déjà générés"):
    p, q, d = pair.private.p, pair.private.q, pair.private.exponent
    totient = (p - 1) * (q - 1)
    st.code(
        f"p = {p}\nq = {q}\nφ(n) = {totient}\nd = {d}\ne × d mod φ(n) = {(pair.public.exponent * d) % totient}",
        language=None,
        wrap_lines=True,
    )

if "encrypted" in st.session_state:
    st.subheader("Blocs chiffrés")
    st.code(str(st.session_state["encrypted"]), language=None, wrap_lines=True)
if "decrypted" in st.session_state:
    st.subheader("Message déchiffré")
    st.text(st.session_state["decrypted"])
