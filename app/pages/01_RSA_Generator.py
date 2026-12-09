"""Génération interactive et aller-retour de chiffrement."""

import streamlit as st

from app.components.shared import SCENARIOS, public_key_panel
from src.config import REFERENCE_BITS, TOY_BITS
from src.models import Scenario
from src.rsa.decryption import decrypt_oaep, decrypt_text
from src.rsa.encryption import encrypt_oaep, encrypt_text
from src.rsa.keygen import GenerationLimit, generate_reference, generate_toy, reference_public

st.title("Générateur RSA")
st.caption("Expérience automatisée · clés synthétiques, chiffrement et déchiffrement.")
with st.form("generator"):
    scenario = st.selectbox("Scénario", tuple(Scenario), format_func=SCENARIOS.__getitem__)
    bits = st.select_slider(
        "Taille pédagogique en bits",
        options=TOY_BITS,
        value=24,
        help="La référence OAEP utilise toujours un module de 2048 bits.",
    )
    generate = st.form_submit_button("Générer les clés", type="primary")
if generate:
    try:
        with st.spinner("Génération des clés…"):
            keys = (
                generate_reference()
                if scenario is Scenario.SECURE_REFERENCE
                else generate_toy(scenario, bits)
            )
        st.session_state["generated"] = (scenario, keys)
        st.session_state.pop("encrypted", None)
        st.session_state.pop("decrypted", None)
    except GenerationLimit as error:
        st.error(str(error))

if "generated" not in st.session_state:
    st.info("Générez un scénario pour afficher ses paramètres publics.")
    st.stop()

current, keys = st.session_state["generated"]
reference = current is Scenario.SECURE_REFERENCE
st.subheader(SCENARIOS[current])
if reference:
    public_key_panel(reference_public(keys), "rsa-oaep")
    st.caption(f"RSA-OAEP avec SHA-256 · {REFERENCE_BITS} bits · 190 octets UTF-8 au maximum.")
else:
    st.warning("Le RSA sans padding et les tailles affichées sont réservés à l’apprentissage.")
    for index, pair in enumerate(keys, 1):
        st.markdown(f"**Clé publique {index}**")
        public_key_panel(pair.public, f"rsa-lab-{index}")
    if st.checkbox("Afficher les paramètres privés pédagogiques"):
        for index, pair in enumerate(keys, 1):
            p, q, d = pair.private.p, pair.private.q, pair.private.exponent
            st.code(
                f"Clé {index}\np = {p}\nq = {q}\nφ(n) = {(p - 1) * (q - 1)}\nd = {d}",
                language=None,
                wrap_lines=True,
            )
    st.latex(r"n=pq,\qquad \varphi(n)=(p-1)(q-1),\qquad ed\equiv1\pmod{\varphi(n)}")

st.subheader("Chiffrement et déchiffrement")
with st.form("message"):
    text = st.text_input("Message UTF-8", max_chars=256)
    submitted = st.form_submit_button("Chiffrer", type="primary")
if submitted:
    st.session_state.pop("encrypted", None)
    st.session_state.pop("decrypted", None)
    try:
        st.session_state["encrypted"] = (
            encrypt_oaep(text, keys) if reference else encrypt_text(text, keys[0].public)
        )
    except ValueError as error:
        st.error(str(error))

if "encrypted" in st.session_state:
    ciphertext = st.session_state["encrypted"]
    st.code(ciphertext.hex() if reference else str(ciphertext), language=None, wrap_lines=True)
    if st.button("Déchiffrer"):
        try:
            st.session_state["decrypted"] = (
                decrypt_oaep(ciphertext, keys) if reference else decrypt_text(ciphertext, keys[0])
            )
        except ValueError as error:
            st.error(str(error))
    if "decrypted" in st.session_state:
        st.success("Message déchiffré")
        st.text(st.session_state["decrypted"])
