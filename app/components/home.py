"""Tableau de bord."""

import streamlit as st

from app.components.shared import display_table, get_results, get_validation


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
        "Synthèse des expériences automatisées · génération, audit, chiffrement et déchiffrement."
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
    st.subheader("Dernières mesures")
    if data.empty:
        st.info("Le jeu de mesures public est absent. Générez-le avec le script de benchmark.")
    else:
        display_table(data.tail(8).iloc[::-1])
    st.subheader("Parcours du laboratoire")
    first, second, third = st.columns(3)
    with first:
        st.page_link("pages/01_RSA_Generator.py", label="Générer une clé", icon=":material/key:")
        st.caption("Examinez n et e, puis testez un aller-retour.")
    with second:
        st.page_link(
            "pages/02_Attack_Center.py",
            label="Contrôler la génération",
            icon=":material/verified_user:",
        )
        st.caption("Vérifiez la taille et les propriétés des facteurs connus.")
    with third:
        st.page_link(
            "pages/04_Benchmark.py", label="Explorer les mesures", icon=":material/monitoring:"
        )
        st.caption("Filtrez les résultats par scénario, opération et taille.")
    st.caption("Alaaeddine Khassali · Reda Chouikh · Mohamed Wadi")
