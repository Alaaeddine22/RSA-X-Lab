"""Exploration des chronométrages."""

import plotly.express as px
import streamlit as st

from app.components.charts import COLORS, archive_chart_note, build_charts
from app.components.lesson_results import render_lesson_results
from app.components.quantum_results import render_quantum_measures
from app.components.scientific_methods import render_method_comparison
from app.components.session_results import render_session_results
from app.components.shared import OPERATIONS, SCENARIOS, display_table, downloads, get_results
from src.config import CLOSE_DISTANCE


def render_spacing_results() -> None:
    st.subheader("Comparaison des premiers proches et éloignés")
    data = get_results("sprint_9_spacing/benchmark.json")
    if data.empty:
        st.info("Lancez le benchmark avec l’option --compare-spacing pour collecter ces mesures.")
        return
    operations = [
        operation.value for operation in OPERATIONS if operation.value in set(data["operation"])
    ]
    operation = st.selectbox(
        "Opération de la comparaison",
        operations,
        format_func=OPERATIONS.__getitem__,
        key="spacing_operation",
    )
    selected = data.loc[data["operation"] == operation]
    complete = selected.dropna(subset=["prime_distance"])
    if not complete.empty:
        figure = px.scatter(
            complete.assign(
                duration_us=complete["elapsed_ns"] / 1000,
                scenario=complete["scenario"].map(SCENARIOS),
                taille=complete["modulus_bits"].astype(str),
            ),
            x="prime_distance",
            y="duration_us",
            color="taille",
            symbol="scenario",
            log_x=True,
            log_y=True,
            title=f"{OPERATIONS[operation]} selon la distance des facteurs",
            labels={
                "prime_distance": "Distance |p − q| (entier)",
                "duration_us": "Durée (µs)",
                "taille": "Taille (bits)",
                "scenario": "Scénario",
            },
            template="plotly_dark",
            color_discrete_sequence=[*COLORS, "#EF4444"],
        )
        figure.add_vline(x=CLOSE_DISTANCE, line_dash="dash", line_color="#94A3B8")
        st.plotly_chart(figure, theme=None)
    st.caption(
        f"Source : sprint_9_spacing/benchmark.json · N = {len(complete)} observation(s) tracée(s) "
        f"sur {len(selected)} · {int(selected['success'].sum())} validation(s) dans le budget. "
        f"Axes logarithmiques, seuil pédagogique de {CLOSE_DISTANCE} indiqué par le trait vertical. "
        "Comparer les points d’une même taille. Le scénario change aussi la sélection des premiers. "
        "Ce graphique décrit le coût de l’opération affichée."
    )
    downloads(selected, "rsa-x-lab-comparaison-ecarts")


def render_classroom_benchmark() -> None:
    data = get_results("classroom_search/benchmark.json")
    if data.empty:
        return
    st.subheader("Recherche de facteurs · collecte pédagogique")
    st.caption(
        f"Source : classroom_search/benchmark.json · {len(data)} calculs réels sur modules synthétiques de 16 et 24 bits. Le temps comprend la vérification des facteurs, pas le démarrage d’un processus. Le contrôle copremier est censé ne trouver aucun facteur."
    )
    display = data.assign(duration_us=data["elapsed_ns"] / 1000)
    figure = px.box(
        display,
        x="scenario",
        y="duration_us",
        color="method",
        facet_col="bits",
        points="all",
        labels={
            "scenario": "Scénario",
            "duration_us": "Durée (µs)",
            "method": "Méthode",
            "bits": "Bits",
        },
        template="plotly_dark",
    )
    st.plotly_chart(figure, theme=None)
    st.caption(
        "Comparer les distributions d’une même méthode par taille et scénario ; les temps dépendent de la machine."
    )
    st.dataframe(
        display.groupby(["bits", "scenario", "method"])
        .agg(
            observations=("trial", "size"),
            calcul_median_us=("duration_us", "median"),
            etapes_medianes=("iterations", "median"),
            validations=("validation_correct", "sum"),
        )
        .reset_index(),
        hide_index=True,
    )
    downloads(data, "rsa-x-lab-recherches")


st.title("Mesures")
st.subheader("Collecte historique des opérations RSA")
st.caption(
    "Résultats des expériences automatisées · génération, audit, chiffrement, déchiffrement et "
    "aller-retour complet. L’aller-retour couvre les deux étapes du même essai."
)
st.caption("Le budget est contrôlé à la fin de l’opération. Il ne provoque aucun arrêt en cours.")
st.info(
    "Expériences de cryptanalyse indisponibles dans les archives historiques. Les recherches pédagogiques locales apparaissent dans les mesures du catalogue."
)
data = get_results()
if data.empty:
    st.info("Générez les résultats publics avec le script de benchmark.")
    render_spacing_results()
    render_method_comparison()
    render_classroom_benchmark()
    render_lesson_results()
    render_session_results()
    render_quantum_measures()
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
        st.caption(archive_chart_note(label, filtered))
    with table:
        display_table(filtered)
        downloads(filtered, "rsa-x-lab-mesures")

render_spacing_results()
render_method_comparison()
render_classroom_benchmark()
render_lesson_results()
render_session_results()
render_quantum_measures()
