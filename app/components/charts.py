"""Graphiques Plotly construits à partir des mesures filtrées."""

import pandas as pd
import plotly.express as px
from plotly.graph_objects import Figure

from app.components.shared import OPERATIONS, SCENARIOS

COLORS = ["#22C55E", "#38BDF8", "#F59E0B", "#C4B5FD", "#F472B6"]
LABELS = {
    "ms": "Durée (ms)",
    "modulus_bits": "Taille du module (bits)",
    "scenario": "Scénario",
    "operation": "Opération",
    "success_pct": "Mesures validées (%)",
    "timeout": "Dépassements",
    "prime_distance": "Distance |p − q|",
}


def build_charts(data: pd.DataFrame) -> dict[str, Figure]:
    df = data.assign(
        ms=data["elapsed_ns"] / 1_000_000,
        scenario=data["scenario"].map(SCENARIOS),
        operation=data["operation"].map(OPERATIONS),
    )
    aggregate = df.groupby(["scenario", "operation", "modulus_bits"], as_index=False).agg(
        ms=("ms", "median"), success_pct=("success", "mean"), timeout=("timeout", "sum")
    )
    aggregate["success_pct"] *= 100
    measured = df.dropna(subset=["prime_distance"])
    charts = {
        "Durée médiane par taille": px.line(
            aggregate,
            x="modulus_bits",
            y="ms",
            color="scenario",
            facet_row="operation",
            markers=True,
            log_y=True,
            labels=LABELS,
            color_discrete_sequence=COLORS,
        ),
        "Opérations par scénario": px.box(
            df,
            x="scenario",
            y="ms",
            color="operation",
            log_y=True,
            labels=LABELS,
            color_discrete_sequence=COLORS,
        ),
        "Taux de validation": px.bar(
            aggregate,
            x="modulus_bits",
            y="success_pct",
            color="scenario",
            facet_row="operation",
            barmode="group",
            labels=LABELS,
            color_discrete_sequence=COLORS,
        ),
        "Distribution des durées": px.histogram(
            df,
            x="ms",
            color="scenario",
            facet_row="operation",
            labels=LABELS,
            color_discrete_sequence=COLORS,
        ),
        "Dépassements de budget": px.bar(
            aggregate,
            x="modulus_bits",
            y="timeout",
            color="scenario",
            facet_row="operation",
            barmode="group",
            labels=LABELS,
            color_discrete_sequence=COLORS,
        ),
    }
    if not measured.empty:
        charts["Distance entre facteurs"] = px.scatter(
            measured,
            x="prime_distance",
            y="ms",
            color="scenario",
            symbol="operation",
            log_x=True,
            log_y=True,
            labels=LABELS,
            color_discrete_sequence=COLORS,
        )
    for key, chart in charts.items():
        chart.update_layout(
            title=key,
            template="plotly_dark",
            margin=dict(l=10, r=12, b=16, t=60),
            height=max(420, 175 * len(chart.layout.annotations)),
        )
        chart.for_each_annotation(lambda note: note.update(text=note.text.split("=")[-1]))
    return charts
