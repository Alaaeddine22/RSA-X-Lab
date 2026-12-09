"""Restitution et téléchargements publics."""

import streamlit as st

from app.components.charts import build_charts
from app.components.shared import display_table, downloads, get_results
from src.config import RESULTS

st.title("Rapports")
st.caption("Restitution des expériences automatisées · observations, protocole et graphique.")
st.info(
    "Expériences de cryptanalyse indisponibles. Les exports portent sur les opérations mesurées."
)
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
    chart = build_charts(data)["Durée médiane par taille"]
    st.download_button(
        "Télécharger le graphique interactif", chart.to_html(), "duree-mediane.html", "text/html"
    )

demonstrations = get_results("demonstrations.json")
if not demonstrations.empty:
    st.subheader("Démonstrations mathématiques")
    downloads(demonstrations, "rsa-x-lab-demonstrations")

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
