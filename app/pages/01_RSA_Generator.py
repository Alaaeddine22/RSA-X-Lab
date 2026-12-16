"""Génération interactive et aller-retour de chiffrement."""

from time import perf_counter_ns

import streamlit as st

from app.components.key_catalog import render_key_catalog
from app.components.lab_session import (
    choose_experiment,
    choose_lab_key,
    lab_store,
    record_since,
    register_batch,
    saved_message,
)
from app.components.shared import SCENARIOS, public_key_panel
from app.components.workflow_panel import render_workflow
from src.config import CLOSE_DISTANCE, REFERENCE_BITS, TOY_BITS
from src.models import RSAKeyPair, Scenario
from src.rsa.decryption import decrypt_oaep, decrypt_text
from src.rsa.encryption import encrypt_oaep, encrypt_text
from src.rsa.keygen import GenerationLimit, generate_reference, generate_toy

st.title("Générateur RSA")
if deleted := st.session_state.pop("catalog_deleted", None):
    st.success(f"Clé supprimée · {deleted}")
st.caption("Expérience automatisée · clés synthétiques, chiffrement et déchiffrement.")
with st.form("generator"):
    scenario = st.selectbox(
        "Scénario",
        tuple(Scenario),
        format_func=SCENARIOS.__getitem__,
        help=f"Distance entre facteurs : proches jusqu’à {CLOSE_DISTANCE} inclus, éloignés au-delà.",
    )
    bits = st.select_slider(
        "Taille pédagogique en bits",
        options=TOY_BITS,
        value=24,
        help="La référence OAEP utilise toujours un module de 2048 bits.",
    )
    generate = st.form_submit_button("Générer les clés", type="primary")

if generate:
    with st.spinner("Génération des clés…"):
        start = perf_counter_ns()
        try:
            keys = (
                generate_reference()
                if scenario is Scenario.SECURE_REFERENCE
                else generate_toy(scenario, bits)
            )
        except GenerationLimit as error:
            record_since(
                "Génération des clés", start, "Limite de génération atteinte", operand_bits=bits
            )
            st.error(str(error))
        else:
            elapsed = perf_counter_ns() - start
            batch = keys if isinstance(keys, tuple) else (keys,)
            register_batch(scenario, batch, elapsed)

selected = choose_lab_key("generator")
if selected is None:
    st.info("Générez un scénario pour afficher ses paramètres publics.")
    st.stop()

store = lab_store()
st.subheader(SCENARIOS[selected.scenario])
st.caption(f"UUID · {selected.uuid} · Créée le {selected.created_at} (UTC)")
public_key_panel(
    selected.public,
    f"rsa-{selected.uuid}",
    metadata={
        "key_id": selected.uuid,
        "scenario": selected.scenario.value,
        "created_at": selected.created_at,
    },
)
if selected.scenario is not Scenario.SECURE_REFERENCE:
    st.warning("Le RSA sans padding et les tailles affichées sont réservés à l’apprentissage.")
    if st.checkbox(
        "Afficher les paramètres privés pédagogiques", key=f"private_generator_{selected.uuid}"
    ):
        material = store.material(selected)
        p, q, d = material.private.p, material.private.q, material.private.exponent
        st.code(
            f"p = {p}\nq = {q}\nφ(n) = {(p - 1) * (q - 1)}\nd = {d}",
            language=None,
            wrap_lines=True,
        )
    st.latex(r"n=pq,\qquad \varphi(n)=(p-1)(q-1),\qquad ed\equiv1\pmod{\varphi(n)}")
else:
    st.caption(f"RSA-OAEP avec SHA-256 · {REFERENCE_BITS} bits · 190 octets UTF-8 au maximum.")

st.subheader("Chiffrement et déchiffrement")
experiment = choose_experiment(selected, "generator")
with st.form("message"):
    text = st.text_input("Message UTF-8", max_chars=256)
    submitted = st.form_submit_button("Chiffrer", type="primary", disabled=experiment is not None)
if submitted:
    material = store.material(selected) if selected.scenario is Scenario.SECURE_REFERENCE else None
    start = perf_counter_ns()
    try:
        encrypted = (
            encrypt_text(text, selected.public)
            if material is None
            else encrypt_oaep(text, material)
        )
    except ValueError as error:
        record_since("Chiffrement", start, "Entrée refusée", selected=selected)
        st.error(str(error))
    else:
        message_id = store.add_ciphertext(selected, encrypted, elapsed_ns=perf_counter_ns() - start)
        st.session_state.setdefault("lab_message_choices", {})[selected.uuid] = message_id
        if experiment is not None:
            store.select_experiment(selected, None)
            st.rerun()

message = saved_message(selected, "generator", experiment)
if message:
    ciphertext = message.ciphertext
    plaintext = message.decrypted
    st.code(
        ciphertext.hex() if isinstance(ciphertext, bytes) else str(ciphertext),
        language=None,
        wrap_lines=True,
    )
    if experiment is None and st.button("Déchiffrer"):
        material = store.material(selected)
        start = perf_counter_ns()
        try:
            decrypted = (
                decrypt_text(ciphertext, material)
                if isinstance(material, RSAKeyPair)
                else decrypt_oaep(ciphertext, material)
            )
        except ValueError as error:
            record_since("Déchiffrement", start, "Échec du déchiffrement", selected=selected)
            st.error(str(error))
        else:
            store.save_decrypted(
                selected, message.id, decrypted, elapsed_ns=perf_counter_ns() - start
            )
            plaintext = decrypted
    if plaintext is not None:
        st.success("Message déchiffré")
        st.text(plaintext)

render_key_catalog(selected)

render_workflow(selected)
