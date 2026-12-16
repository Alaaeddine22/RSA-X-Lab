"""Contrôle des propriétés connues à la génération."""

from dataclasses import asdict
from time import perf_counter_ns

import streamlit as st

from app.components.arithmetic_verdicts import render_arithmetic_checks
from app.components.arithmetic_workshop import render_arithmetic_workshop
from app.components.classroom_factor import render_classroom_search
from app.components.demonstrations import render_demo_runner
from app.components.lab_session import (
    choose_experiment,
    choose_lab_key,
    lab_store,
    selected_result,
    show_key_context,
    show_public_parameters,
)
from app.components.scientific_methods import render_method_notes
from app.components.shared import SCENARIOS
from app.components.workflow_panel import render_workflow
from src.arithmetic import ArithmeticChecks, ArithmeticResult, generated_key_identity
from src.config import ROOT
from src.education import division_example, fermat_example, gcd_examples
from src.models import AuditResult, Scenario
from src.rsa.validation import audit_generated

st.title("Audit des clés")
st.caption("Expérience automatisée · audit des facteurs détenus par le générateur du laboratoire.")
selected = choose_lab_key("audit")
experiment = None
if selected is None:
    st.info("Générez d’abord une clé pédagogique.")
    st.page_link(ROOT / "app/pages/01_RSA_Generator.py", label="Ouvrir le générateur")
else:
    show_key_context(selected)
    show_public_parameters(selected.public)
    experiment = choose_experiment(selected, "audit")
    if selected.scenario is Scenario.SECURE_REFERENCE:
        st.info("La référence est contrôlée pendant sa création par Cryptography.")
    else:
        store = lab_store()
        entries = store.batch_keys(selected.batch_id)
        if experiment is None and st.button("Auditer les clés générées", type="primary"):
            keys = tuple(store.material(entry) for entry in entries)
            start = perf_counter_ns()
            results = audit_generated(keys)
            pairs = tuple(zip(entries, results, strict=True))
            selected_report = next(report for entry, report in pairs if entry.uuid == selected.uuid)
            elapsed = perf_counter_ns() - start
            store.save_audit(
                selected,
                [(entry, asdict(report)) for entry, report in pairs],
                elapsed,
                selected_report.valid,
            )

        audited_entries = entries if experiment is None else [selected]
        reports = [
            (entry, data)
            for entry in audited_entries
            if (data := selected_result(entry, experiment, "audit"))
        ]
        if reports:
            st.subheader(SCENARIOS[selected.scenario])
            st.caption(
                "Dernier audit enregistré de chaque clé. Relancez l’audit après une modification du lot."
                if experiment is None
                else "Résultat de l’observation sélectionnée."
            )
            st.table(
                [
                    {
                        "Clé": entry.ordinal + 1,
                        "Sélectionnée": entry.uuid == selected.uuid,
                        "Bits": report.modulus_bits,
                        "Relations RSA valides": report.valid,
                        "Taille pédagogique": report.undersized,
                        "Premiers proches": report.close_primes,
                        "Facteur réutilisé": report.repeated_prime,
                    }
                    for entry, data in reports
                    for report in (AuditResult(**data),)
                ]
            )

st.subheader("Démonstrations pédagogiques")
st.info(
    "La factorisation automatisée est réservée aux clés synthétiques de 16 et 24 bits du catalogue ; aucune clé externe n’est acceptée."
)

presets, interactive, key_lab, methods = st.tabs(
    ["Préréglages", "Exercice indépendant", "Clé du laboratoire", "Méthodes étudiées"],
    default="Clé du laboratoire" if selected else "Exercice indépendant",
)
with presets:
    st.caption("Exemples fixes avec des facteurs publiés et un nombre d’opérations prédéfini.")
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
with key_lab:
    render_classroom_search(selected, experiment)
    if selected and selected.scenario is not Scenario.SECURE_REFERENCE:
        st.caption(
            "Les facteurs déjà détenus de la clé sélectionnée peuvent servir à vérifier l’identité."
        )
        store = lab_store()
        if experiment is None and st.button(
            "Afficher l’identité avec les facteurs de cette clé", key="known_key_identity"
        ):
            material = store.material(selected)
            start = perf_counter_ns()
            identity = generated_key_identity(material)
            elapsed = perf_counter_ns() - start
            store.save_calculation(
                selected,
                "identity",
                asdict(identity),
                "Identité de Fermat sur facteurs détenus",
                elapsed,
                "Identité et module vérifiés"
                if identity.confirmed
                else "Identité ou module invalide",
            )
            st.session_state["shown_identity_key"] = selected.uuid
        if st.session_state.get("shown_identity_key") == selected.uuid:
            data = selected_result(selected, experiment, "identity")
            if data is not None:
                fields = dict(data)
                if fields.get("checks") is not None:
                    fields["checks"] = ArithmeticChecks(**fields["checks"])
                result = ArithmeticResult(**fields)
                if result.confirmed:
                    st.success(result.summary)
                else:
                    st.error("Le produit ne correspond pas au module de la clé.")
                if result.checks is not None:
                    render_arithmetic_checks(result.checks)
                for step in result.steps:
                    st.write(step)
        elif selected_result(selected, experiment, "identity") is not None:
            st.caption("Identité enregistrée. Les étapes privées restent masquées par défaut.")
            if st.button("Consulter l’identité enregistrée", key="restore_identity"):
                st.session_state["shown_identity_key"] = selected.uuid
                st.rerun()
    elif selected:
        st.info("Identité réservée aux clés pédagogiques. La référence OAEP reste séparée.")
    else:
        st.info("Sélectionnez une clé dans le catalogue pour vérifier son identité.")
with interactive:
    render_arithmetic_workshop()
with methods:
    render_method_notes()

if selected:
    render_workflow(selected)
