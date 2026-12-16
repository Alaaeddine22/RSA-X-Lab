"""Tableau de bord."""

import streamlit as st

from app.components.lab_session import lab_store
from app.components.shared import display_table, get_results, get_validation
from app.components.workflow_panel import render_workflow
from src.config import ROOT


def render_home() -> None:
    st.html("""
        <section class="lab-hero">
          <h1>RSA-X-Lab</h1>
          <p class="lab-subtitle">Advanced RSA Cryptanalysis &amp; Weak Key Analysis</p>
          <p>Étudiez la génération des clés RSA, contrôlez les anomalies et mesurez les opérations
          sur des expériences synthétiques.</p>
        </section>
        """)
    st.caption(
        "Synthèse des expériences automatisées archivées RSA · génération, audit, chiffrement et déchiffrement."
    )
    data = get_results()
    operations, observations, success = st.columns(3)
    operations.metric("Opérations mesurées", data["operation"].nunique() if not data.empty else 0)
    observations.metric("Mesures enregistrées", len(data))
    success.metric("Validées dans le budget", f"{data['success'].mean():.1%}" if len(data) else "—")
    from_demo = get_results("demonstrations.json")
    validation = get_validation()
    acceptance = validation.get("acceptance", {})
    tests, experiments, passed, blocked = st.columns(4)
    tests.metric("Tests exécutés", validation.get("tests", "—"))
    experiments.metric(
        "Expériences enregistrées",
        (data["experiment_id"].nunique() if not data.empty else 0) + len(from_demo),
        help="Lots historiques plus exécutions des démonstrations mathématiques.",
    )
    passed.metric("Critères validés", acceptance.get("PASS", "—"))
    blocked.metric("Critères bloqués", acceptance.get("BLOCKED", "—"))
    if validation:
        st.caption("Tests et critères issus de la dernière recette locale publiée.")
    searches = get_results("classroom_search/benchmark.json")
    if not searches.empty:
        st.caption(
            f"Nouvelle collecte classique : {len(searches)} recherches et contrôles. "
            "Retrouvez leurs résultats et les observations locales dans Mesures."
        )
    st.subheader("Dernières mesures RSA archivées")
    if data.empty:
        st.info("Le jeu de mesures public est absent. Générez-le avec le script de benchmark.")
    else:
        display_table(data.tail(8).iloc[::-1])
    st.subheader("Parcours du laboratoire")
    first, second, third = st.columns(3)
    with first:
        st.page_link(
            ROOT / "app/pages/01_RSA_Generator.py", label="Générer une clé", icon=":material/key:"
        )
        st.caption("Examinez n et e, puis testez un aller-retour.")
    with second:
        st.page_link(
            ROOT / "app/pages/02_Attack_Center.py",
            label="Auditer et rechercher les facteurs",
            icon=":material/verified_user:",
        )
        st.caption(
            "Contrôlez les paramètres ; lancez une recherche sur une clé de cours de 16 ou 24 bits."
        )
    with third:
        st.page_link(
            ROOT / "app/pages/04_Benchmark.py",
            label="Explorer les mesures",
            icon=":material/monitoring:",
        )
        st.caption("Filtrez les résultats par scénario, opération et taille.")
    store = lab_store()
    keys = store.list_keys()
    current = st.session_state.get("lab_selected")
    active = next((key for key in keys if key.id == current), None)
    if active is None:
        active = next((key for key in keys if key.uuid == store.active()), None)
    if active is not None:
        st.caption(f"Catalogue local : {len(keys)} clés sauvegardées.")
        render_workflow(active)
    st.caption("Alaaeddine Khassali · Reda Chouikh · Mohamed Wadi")
