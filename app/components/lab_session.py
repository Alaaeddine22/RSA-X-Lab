"""Sélection de la session et accès au catalogue SQLite commun."""

from functools import lru_cache
from pathlib import Path
from time import perf_counter_ns

import streamlit as st

from app.components.shared import SCENARIOS
from src.lab_store import KeyMaterial, LaboratoryStore, SavedKey, SavedMessage, storage_directory
from src.models import RSAPublicKey, Scenario


@lru_cache(maxsize=8)
def _store(directory: Path) -> LaboratoryStore:
    return LaboratoryStore(directory)


def lab_store() -> LaboratoryStore:
    return _store(storage_directory().resolve())


def key_label(key: SavedKey) -> str:
    return (
        f"Lot {key.batch_id} · Clé {key.ordinal + 1} · "
        f"{SCENARIOS[key.scenario]} · {key.public.modulus.bit_length()} bits"
    )


def register_batch(
    scenario: Scenario,
    keys: tuple[KeyMaterial, ...],
    elapsed_ns: int,
) -> SavedKey:
    saved = lab_store().save_batch(scenario, keys, elapsed_ns=elapsed_ns)
    st.session_state["lab_selected"] = saved.id
    return saved


def choose_lab_key(page: str) -> SavedKey | None:
    store = lab_store()
    options = {key.id: key for key in store.list_keys()}
    if not options:
        return None
    current = st.session_state.get("lab_selected")
    if current not in options:
        active = store.active()
        current = next(
            (key.id for key in options.values() if key.uuid == active), next(iter(options))
        )
        st.session_state["lab_selected"] = current

    widget = f"lab_choice_{page}"

    def sync() -> None:
        choice = st.session_state[widget]
        if choice in options and store.select(options[choice].uuid):
            st.session_state["lab_selected"] = choice

    if st.session_state.get(widget) != current:
        st.session_state[widget] = current
    choice = st.selectbox(
        "Clé du laboratoire",
        tuple(options),
        index=None,
        format_func=lambda item: key_label(options[item]),
        key=widget,
        on_change=sync,
    )
    return options[choice]


def choose_experiment(selected: SavedKey, page: str) -> dict | None:
    store = lab_store()
    rows = {row["experiment_id"]: row for row in store.observations(selected)}
    if not rows:
        return None
    widget = f"lab_experiment_{page}_{selected.uuid}"
    current = store.active_experiment(selected)
    current = current if current in rows else None
    if st.session_state.get(widget) != current:
        st.session_state[widget] = current

    def sync() -> None:
        store.select_experiment(selected, st.session_state[widget])

    choice = st.selectbox(
        "Expérience enregistrée",
        (None, *reversed(rows)),
        format_func=lambda item: (
            "Toutes les opérations de cette clé"
            if item is None
            else f"N° {item} · {rows[item]['operation']} · {rows[item]['created_at']}"
        ),
        key=widget,
        on_change=sync,
    )
    row = rows.get(choice)
    if row is not None:
        st.caption(f"Observation n° {choice} · {row['operation']} · {row['status']}.")
        st.caption(
            "Historique : consultez le résultat enregistré. Revenez au parcours actif pour lancer une nouvelle expérience."
        )
        if st.button("Revenir au parcours actif", key=f"live_{page}_{selected.uuid}"):
            store.select_experiment(selected, None)
            st.rerun()
    return row


def show_key_context(selected: SavedKey) -> None:
    st.caption(f"{key_label(selected)} · UUID {selected.uuid}")


def selected_result(selected: SavedKey, experiment: dict | None, kind: str) -> dict | None:
    store = lab_store()
    if experiment is not None:
        return store.experiment_result(selected, experiment["experiment_id"], kind)
    return store.result(selected, kind)


def show_public_parameters(public: RSAPublicKey) -> None:
    st.code(f"n = {public.modulus}\ne = {public.exponent}", language=None, wrap_lines=True)


def saved_message(
    selected: SavedKey, page: str, experiment: dict | None = None
) -> SavedMessage | None:
    store = lab_store()
    if experiment is not None:
        if (message_id := experiment["message_id"]) is not None:
            message = store.message(selected, message_id)
            if experiment["operation"] != "Déchiffrement":
                return SavedMessage(message.id, message.ciphertext, None)
            return message
        st.caption("Aucun chiffré associé à cette observation.")
        return None
    versions = store.message_versions(selected)
    if not versions:
        return None
    message_id = next(iter(versions))
    if len(versions) > 1:
        selections = st.session_state.setdefault("lab_message_choices", {})
        widget = f"message_choice_{page}_{selected.uuid}"
        current = selections.get(selected.uuid)
        current = current if current in versions else message_id
        if st.session_state.get(widget) != current:
            st.session_state[widget] = current
        message_id = st.selectbox(
            "Chiffré sauvegardé",
            tuple(versions),
            index=None,
            format_func=lambda item: f"Message {item} · {versions[item]}",
            key=widget,
        )
        selections[selected.uuid] = message_id
    return store.message(selected, message_id)


def observations() -> list[dict]:
    rows = lab_store().observations()
    for row in rows:
        if row["scenario"] is not None:
            row["scenario"] = SCENARIOS[Scenario(row["scenario"])]
    return rows


def record_observation(
    operation: str,
    elapsed_ns: int,
    result: str,
    *,
    selected: SavedKey | None = None,
    operand_bits: int | None = None,
    scope: str = "Clé du laboratoire",
    batch_wide: bool = False,
    details: dict | None = None,
    status: str = "Non classé",
    iterations: int | None = None,
) -> None:
    lab_store().record(
        operation,
        elapsed_ns,
        result,
        scope=scope,
        selected=selected,
        batch_wide=batch_wide,
        operand_bits=operand_bits,
        details=details,
        status=status,
        iterations=iterations,
    )


def record_since(
    operation: str,
    start: int,
    result: str,
    *,
    selected: SavedKey | None = None,
    operand_bits: int | None = None,
    scope: str = "Clé du laboratoire",
    status: str = "Échoué",
) -> None:
    record_observation(
        operation,
        perf_counter_ns() - start,
        result,
        selected=selected,
        operand_bits=operand_bits,
        scope=scope,
        status=status,
    )
