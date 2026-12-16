"""A separate, bounded search for the generated teaching key."""

from dataclasses import asdict

import streamlit as st

from app.components.lab_session import lab_store, selected_result
from src.classroom_experiment import run_classroom
from src.classroom_factorization import MAX_BITS, MAX_STEPS, Method
from src.execution import ExecutionStatus
from src.lab_store import SavedKey
from src.models import Scenario


def render_classroom_search(selected: SavedKey | None, experiment: dict | None) -> None:
    st.subheader("Recherche de facteurs · module sélectionné")
    st.caption(
        "Expérience effective sur des clés créées dans ce laboratoire, 16 ou 24 bits uniquement. Le moteur reçoit les modules publics, jamais p, q ou d. Les résultats ne sont pas exportés comme paramètres privés."
    )
    if (
        selected is None
        or selected.scenario is Scenario.SECURE_REFERENCE
        or selected.public.modulus.bit_length() > MAX_BITS
    ):
        st.info("Générez ou sélectionnez une clé pédagogique de 16 ou 24 bits.")
        return
    st.write(f"Module de cette clé : {selected.public.modulus}")
    store = lab_store()
    peers = [
        key
        for key in store.batch_keys(selected.batch_id)
        if key.uuid != selected.uuid and key.public.modulus != selected.public.modulus
    ]
    method = st.selectbox("Méthode de recherche", tuple(Method), key="classroom_search_method")
    limit = st.number_input(
        "Plafond de recherche (étapes)", 1, MAX_STEPS, MAX_STEPS, key="classroom_search_limit"
    )
    deadline = st.number_input(
        "Délai maximal du processus (ms)", 1, 10000, 5000, key="classroom_search_deadline"
    )
    if method is Method.GCD and not peers:
        st.info("Générez un lot de deux clés avec facteur réutilisé pour cette méthode.")
    elif experiment is None and st.button(
        "Lancer la recherche pédagogique", key="classroom_search_run"
    ):
        with st.spinner("Recherche sur les modules publics…"):
            observation = run_classroom(
                method,
                selected.public,
                peer=peers[0].public if method is Method.GCD else None,
                limit=limit,
                deadline_ms=deadline,
            )
        result = observation.result
        status = (
            "Réussi"
            if result.factors
            else "Échoué"
            if result.status is ExecutionStatus.COMPLETED or result.status is ExecutionStatus.ERROR
            else "Interrompu"
        )
        store.save_factor_experiment(
            selected,
            {
                **asdict(result),
                "method": method.value,
                "wall_ns": observation.wall_ns,
                "limit": limit,
                "deadline_ms": deadline,
            },
            method.value,
            observation.wall_ns,
            status,
            result.steps,
        )
    if data := selected_result(selected, experiment, "factor_search"):
        st.caption(
            f"Observation enregistrée · {data['method']} · {data['status']} · {data['steps']} étapes · processus {data['wall_ns'] / 1e6:.3f} ms"
        )
        if data["factors"]:
            p, q = data["factors"]
            st.success("Décomposition calculée et vérifiée.")
            st.code(f"{selected.public.modulus} = {p} × {q}", language=None)
        else:
            st.warning("Aucune paire de facteurs premiers distincts obtenue dans le budget.")
