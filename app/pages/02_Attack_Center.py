"""Contrôle des propriétés connues à la génération."""

import streamlit as st

from app.components.demonstrations import render_demo_runner
from app.components.shared import SCENARIOS
from src.education import division_example, fermat_example, gcd_examples
from src.models import Scenario
from src.rsa.validation import audit_generated

st.title("Audit des clés")
st.caption("Expérience automatisée · audit des facteurs détenus par le générateur du laboratoire.")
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

st.subheader("Démonstrations pédagogiques")
st.caption("Exemples fixes avec des facteurs publiés et un nombre d’opérations prédéfini.")
st.info(
    "La factorisation automatisée de modules et la récupération de clé privée sont indisponibles."
)

with st.expander("Taille du module · division d’essai"):
    st.write("Vérification des divisions par trois diviseurs candidats annoncés.")
    for n, divisor, quotient, remainder in division_example():
        st.latex(rf"{n}={divisor}\cdot{quotient}+{remainder}")
    st.caption("Les deux égalités à reste nul vérifient les diviseurs donnés.")
with st.expander("Facteurs proches · identité de Fermat"):
    n, a, b = fermat_example()
    st.write(
        "À partir des facteurs déjà connus 13 et 17, on calcule leur moyenne et leur demi-différence."
    )
    st.latex(rf"{n}=13\cdot17={a}^2-{b}^2")
with st.expander("Facteur réutilisé · PGCD"):
    for left, right, common in gcd_examples():
        st.latex(rf"\mathrm{{PGCD}}({left},{right})={common}")
    st.caption("143 et 187 partagent 11. La paire témoin 143 et 85 a un PGCD égal à 1.")

render_demo_runner()
