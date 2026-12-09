"""Exploration des chronométrages."""

import streamlit as st

from app.components.charts import build_charts
from app.components.lesson_results import render_lesson_results
from app.components.shared import OPERATIONS, SCENARIOS, display_table, downloads, get_results

st.title("Mesures")
st.caption(
    "Résultats des expériences automatisées · génération, audit, chiffrement, déchiffrement et "
    "aller-retour complet. L’aller-retour couvre les deux étapes du même essai."
)
st.caption("Le budget est contrôlé à la fin de l’opération. Il ne provoque aucun arrêt en cours.")
st.info(
    "Expériences de cryptanalyse indisponibles. Les graphiques affichent les opérations mesurées."
)
data = get_results()
if data.empty:
    st.info("Générez les résultats publics avec le script de benchmark.")
    render_lesson_results()
    st.stop()
filters = st.columns(3)
scenarios = sorted(data["scenario"].unique())
operations = [key.value for key in OPERATIONS if key in set(data["operation"])]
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
else:
    trace, table = st.tabs(["Graphiques", "Données"])
    with trace:
        charts = build_charts(filtered)
        label = st.selectbox("Graphique", tuple(charts))
        st.plotly_chart(charts[label], theme=None)
    with table:
        display_table(filtered)
        downloads(filtered, "rsa-x-lab-mesures")

render_lesson_results()
