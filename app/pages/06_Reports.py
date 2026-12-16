"""Restitution et téléchargements publics."""

import streamlit as st

from app.components.charts import archive_chart_note, build_charts
from app.components.lab_session import (
    choose_experiment,
    choose_lab_key,
    lab_store,
    show_key_context,
)
from app.components.quantum_results import render_quantum_exports
from app.components.shared import display_table, downloads, get_results
from src.config import RESULTS
from src.reporting.laboratory import public_report

st.title("Rapports")
st.caption("Restitution des expériences automatisées · observations, protocole et graphique.")
st.info(
    "Les exports distinguent les recherches pédagogiques des opérations RSA historiques. Les paramètres privés ne sont pas exportés."
)
st.subheader("Catalogue local")
selected = choose_lab_key("reports")
if selected:
    show_key_context(selected)
    experiment = choose_experiment(selected, "reports")
    scope = st.radio("Périmètre de l’export", ("Sélection", "Lot complet"), horizontal=True)
    batch = scope == "Lot complet"
    csv, report_json, count = public_report(
        lab_store(),
        selected,
        experiment["experiment_id"] if experiment and not batch else None,
        batch=batch,
    )
    st.caption(f"Source : SQLite local · {count} observation(s) · paramètres publics uniquement.")
    if count:
        left, right = st.columns(2)
        left.download_button("Exporter le catalogue (CSV)", csv, "laboratoire.csv", "text/csv")
        right.download_button(
            "Exporter le catalogue (JSON)", report_json, "laboratoire.json", "application/json"
        )
else:
    st.info("Générez une clé pour exporter les expériences du catalogue.")

st.subheader("Collectes historiques")
data = get_results()
if data.empty:
    st.info("Le jeu public de mesures est absent.")
else:
    st.subheader("Observations")
    with st.expander("Consulter le tableau"):
        display_table(data)
    downloads(data, "rsa-x-lab-mesures")
    available = RESULTS / "metadata.json"
    if available.is_file():
        st.download_button(
            "Télécharger le protocole d’exécution",
            available.read_bytes(),
            "metadata.json",
            "application/json",
        )
    chart_label = "Durée médiane par taille"
    chart = build_charts(data)[chart_label]
    chart_note = archive_chart_note(chart_label, data)
    chart.update_layout(title_text=f"{chart_label}<br><sup>{chart_note}</sup>")
    st.caption(chart_note)
    st.download_button(
        "Télécharger le graphique interactif", chart.to_html(), "duree-mediane.html", "text/html"
    )

demonstrations = get_results("demonstrations.json")
if not demonstrations.empty:
    st.subheader("Démonstrations mathématiques")
    downloads(demonstrations, "rsa-x-lab-demonstrations")

spacing = get_results("sprint_9_spacing/benchmark.json")
if not spacing.empty:
    st.subheader("Comparaison des écarts entre premiers")
    st.caption(
        f"Source : sprint_9_spacing/benchmark.json · {len(spacing)} opérations RSA mesurées."
    )
    downloads(spacing, "rsa-x-lab-comparaison-ecarts")
    protocol = RESULTS / "sprint_9_spacing" / "metadata.json"
    if protocol.is_file():
        st.download_button(
            "Télécharger le protocole de comparaison",
            protocol.read_bytes(),
            "sprint-9-comparaison.json",
            "application/json",
        )

experiments = lab_store().quantum_experiments()
if experiments:
    st.subheader("Simulations du laboratoire quantique")
    st.caption(
        f"Source · SQLite local · {len(experiments)} tentative(s) de simulation Aer sur CPU."
    )
    render_quantum_exports(experiments, key="quantum_reports")

searches = get_results("classroom_search/benchmark.json")
if not searches.empty:
    st.subheader("Collecte de recherches pédagogiques")
    st.caption(
        f"Source : {len(searches)} calculs réels de cours, paramètres agrégés sans facteurs privés."
    )
    downloads(searches, "rsa-x-lab-recherches")

st.subheader("Recommandations")
st.markdown("""
- Confier la génération des clés et le remplissage à une bibliothèque cryptographique reconnue.
- Appliquer les exigences de taille et de durée de vie du référentiel de l’organisation.
- Employer RSA-OAEP lorsque le protocole requiert un chiffrement RSA moderne.
- Renouveler et révoquer les clés exposées selon le processus de l’organisation.
""")
st.markdown(
    "[RFC 8017](https://www.rfc-editor.org/info/rfc8017/) · "
    "[Documentation Cryptography](https://cryptography.io/en/stable/hazmat/primitives/asymmetric/rsa/)"
)
