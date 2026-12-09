"""Contrôle des propriétés connues à la génération."""

import streamlit as st

from app.components.shared import SCENARIOS
from src.models import Scenario
from src.rsa.validation import audit_generated

st.title("Audit des clés")
st.write("Contrôlez les facteurs déjà détenus par le générateur du laboratoire.")
if "generated" in st.session_state:
    scenario, keys = st.session_state["generated"]
    if scenario is Scenario.SECURE_REFERENCE:
        st.info("La référence est contrôlée pendant sa création par Cryptography.")
    elif st.button("Auditer les clés générées", type="primary"):
        reports = audit_generated(keys)
        st.subheader(SCENARIOS[scenario])
        st.table(
            [
                {
                    "Clé": index,
                    "Bits": report.modulus_bits,
                    "Relations RSA valides": report.valid,
                    "Taille pédagogique": report.undersized,
                    "Premiers proches": report.close_primes,
                    "Facteur réutilisé": report.repeated_prime,
                }
                for index, report in enumerate(reports, 1)
            ]
        )
else:
    st.info("Générez d’abord une clé pédagogique.")
    st.page_link("pages/01_RSA_Generator.py", label="Ouvrir le générateur")

st.subheader("Pourquoi contrôler les facteurs ?")
with st.expander("Taille du module · division d’essai"):
    st.write(
        "La division d’essai illustre la recherche de petits diviseurs. Un module trop court "
        "réduit le travail nécessaire pour étudier ses facteurs."
    )
with st.expander("Facteurs proches · identité de Fermat"):
    st.latex(r"221=13\cdot17=15^2-2^2")
    st.write(
        "Dans cet exemple annoté, la proximité des facteurs 13 et 17 donne une petite "
        "différence entre un carré et le module."
    )
with st.expander("Facteur réutilisé · PGCD"):
    st.latex(r"143=11\cdot13,\quad 187=11\cdot17,\quad \mathrm{PGCD}(143,187)=11")
    st.write("Les deux produits illustrent le risque créé par la réutilisation d’un facteur.")
