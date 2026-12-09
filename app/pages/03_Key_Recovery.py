"""Lecture des relations de la clé détenue et du chiffrement de session."""

import streamlit as st

from src.models import Scenario

st.title("Calculs RSA")
st.latex(r"\varphi(n)=(p-1)(q-1),\qquad ed\equiv1\pmod{\varphi(n)}")
st.latex(r"C=M^e\bmod n,\qquad M=C^d\bmod n")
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
