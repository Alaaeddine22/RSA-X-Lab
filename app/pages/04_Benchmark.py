"""Exploration des chronométrages."""

import streamlit as st

from app.components.charts import build_charts
from app.components.shared import OPERATIONS, SCENARIOS, display_table, downloads, get_results

st.title("Mesures")
st.caption(
    "Les durées mesurent la génération, l’audit local et l’aller-retour de chiffrement. "
    "Un dépassement signifie que la mesure a franchi le budget configuré."
)
data = get_results()
if data.empty:
    st.info("Générez les résultats publics avec le script de benchmark.")
    st.stop()
filters = st.columns(3)
scenarios = sorted(data["scenario"].unique())
operations = sorted(data["operation"].unique())
bits = sorted(data["modulus_bits"].unique())
scenario = filters[0].multiselect(
    "Scénarios", scenarios, default=scenarios, format_func=SCENARIOS.__getitem__
)
operation = filters[1].multiselect(
    "Opérations", operations, default=operations, format_func=OPERATIONS.__getitem__
)
sizes = filters[2].multiselect("Tailles en bits", bits, default=bits)
filtered = data.loc[
    data["scenario"].isin(scenario)
    & data["operation"].isin(operation)
    & data["modulus_bits"].isin(sizes)
]
if filtered.empty:
    st.info("Aucune mesure ne correspond à ces filtres.")
    st.stop()
trace, table = st.tabs(["Graphiques", "Données"])
with trace:
    charts = build_charts(filtered)
    label = st.selectbox("Graphique", tuple(charts))
    st.plotly_chart(charts[label], theme=None)
with table:
    display_table(filtered)
    downloads(filtered, "rsa-x-lab-mesures")
