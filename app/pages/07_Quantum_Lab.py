"""Estimation de phase simulée et références des cas de cours."""

import streamlit as st

from app.components.lab_session import lab_store
from app.components.quantum_results import (
    experiment_label,
    render_experiment,
    render_quantum_exports,
)
from src.quantum.circuits import modular_circuit, phase_circuit
from src.quantum.metrics import MAX_TRIAL_PERIOD, reference_congruence, reference_factors_match
from src.quantum.models import (
    MAX_DEADLINE_MS,
    MAX_SHOTS,
    MIN_SHOTS,
    REFERENCES,
    Example,
    SimulationConfig,
)
from src.quantum.simulator import simulate

st.title("Laboratoire quantique — Shor")
st.info(
    "Deux modes sur CPU : estimation de phase d’un cycle déjà connu, ou recherche modulaire sans période donnée. "
    "Les périodes et facteurs de 15 et 21 sont des références de cours. "
    "Le mode modulaire séparé calcule les facteurs sur ces deux exemples minuscules."
)
st.caption(
    "Le simulateur calcule le comportement du circuit sur CPU. Un ordinateur quantique prépare "
    "et mesure des qubits physiques. Les clés RSA du catalogue nécessiteraient d’autres circuits "
    "et davantage de qubits. La taille d’un vecteur d’état dense double par qubit ajouté."
)
with st.expander("Comprendre le circuit, étape par étape"):
    st.markdown("""
1. **Superposition.** Les portes Hadamard préparent les six qubits du registre de phase.
2. **Opération contrôlée.** En mode cycle connu, les décalages encodent le cycle fourni. En mode modulaire, le circuit applique une multiplication modulaire définie par N ; la période n’est pas fournie.
3. **Fourier quantique inverse.** Cette transformation concentre les probabilités près des cases y correspondant aux phases k/r sur la grille y/64.
4. **Mesure.** Chaque tirage produit six bits. Pour r = 4, les pics tombent exactement sur la grille. Pour r = 6, certains pics s’étalent sur plusieurs cases.
5. **Lien avec Shor.** Dans l’algorithme complet, la période provient d’une opération modulaire et peut donner des indices sur les facteurs. Le mode cycle connu s’arrête à l’observation des phases ; le mode modulaire estime la période puis vérifie les facteurs sur les deux cas de cours.
""")
    st.caption(
        f"Estimation après mesure. On examine les grilles de 2 à {MAX_TRIAL_PERIOD} pics, "
        "sans utiliser la période encodée dans cet ajustement. L’estimation exige une seule grille "
        "compatible. Des mesures insuffisantes ou plusieurs grilles compatibles laissent l’estimation indéterminée."
    )
    st.latex(r"\theta_k=k/r,\qquad \theta\approx y/64")

store = lab_store()


def reset_view() -> None:
    st.session_state.pop("quantum_example", None)
    st.session_state.pop("quantum_shots", None)
    st.session_state.pop("quantum_modular", None)
    st.session_state["quantum_history"] = None


with st.form("quantum_simulation"):
    example = st.selectbox(
        "Exemple pédagogique",
        tuple(Example),
        format_func=lambda item: f"N = {item}",
        key="quantum_example",
    )
    modular = st.checkbox(
        "Mode modulaire : rechercher les facteurs sans période fournie", key="quantum_modular"
    )
    shots = st.number_input(
        "Nombre de mesures",
        min_value=MIN_SHOTS,
        max_value=MAX_SHOTS,
        value=512,
        step=128,
        key="quantum_shots",
    )
    st.caption(f"Aer sur CPU · un thread · délai maximal {MAX_DEADLINE_MS // 1000} s.")
    run = st.form_submit_button("Lancer la simulation", type="primary")
    st.form_submit_button("Réinitialiser la vue", on_click=reset_view)

reference = REFERENCES[example]
st.subheader(f"Référence publique · N = {reference.modulus}")
if modular:
    st.caption(
        "Base 2 et module public uniquement. La période n’est pas fournie à la construction du circuit."
    )
else:
    st.write(
        f"Cycle fourni de période r = {reference.period} · "
        f"facteurs donnés {reference.factors[0]} et {reference.factors[1]}."
    )
    st.caption(
        f"Produit de référence vérifié · {reference.factors[0]} × {reference.factors[1]} = {reference.modulus}."
        if reference_factors_match(example)
        else "Le produit des facteurs de référence est incohérent."
    )
    x, remainder = reference_congruence(example)
    st.write(
        f"Sur la période fournie et la base de cours 2, x = 2^(r/2) = {x}. "
        f"Le reste de (x − 1)(x + 1) modulo {reference.modulus} vaut {remainder}."
    )
    st.caption("Cette congruence est vérifiée séparément sur les références publiques.")
with st.expander("Voir le circuit Qiskit"):
    st.code(
        str((modular_circuit if modular else phase_circuit)(example).draw(output="text", fold=-1)),
        language=None,
    )

if run:
    config = SimulationConfig(example, shots, modular=modular)
    with st.spinner("Simulation Aer sur CPU…"):
        saved = store.save_quantum(config, simulate(config))
    st.session_state["quantum_history"] = saved.uuid

st.subheader("Historique persistant")
experiments = {item.uuid: item for item in store.quantum_experiments()}
if experiments:
    if "quantum_history" not in st.session_state:
        st.session_state["quantum_history"] = next(iter(experiments))
    chosen = st.selectbox(
        "Simulation enregistrée",
        (None, *experiments),
        index=None,
        format_func=lambda item: (
            experiment_label(experiments[item]) if item else "Aucune sélection"
        ),
        key="quantum_history",
    )
    if chosen is not None:
        render_experiment(experiments[chosen])
        render_quantum_exports([experiments[chosen]], key="quantum_one")
else:
    st.info("Aucune simulation enregistrée.")
