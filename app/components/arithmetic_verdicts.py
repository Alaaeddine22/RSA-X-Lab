"""Libellés communs des vérifications arithmétiques."""

import streamlit as st

from src.arithmetic import ArithmeticChecks


def render_arithmetic_checks(checks: ArithmeticChecks) -> None:
    for label, verified in (
        ("Calcul mathématiquement correct", checks.calculation_correct),
        ("Décomposition valide pour le module", checks.decomposition_valid),
        ("Primalité des facteurs proposés confirmée", checks.prime_factors_confirmed),
        ("Absence de facteur commun supérieur à 1", checks.common_factor_absent),
    ):
        if verified is not None:
            st.write(f"{label} · {'oui' if verified else 'non'}.")
    if checks.confirmed_divisors is not None:
        divisors = ", ".join(map(str, checks.confirmed_divisors)) or "aucun"
        st.write(f"Diviseurs proposés confirmés · {divisors}.")
    if checks.gcd_value is not None:
        st.write(f"PGCD calculé · {checks.gcd_value}.")
