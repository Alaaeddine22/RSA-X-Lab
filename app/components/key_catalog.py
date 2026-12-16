"""Recherche, comparaison publique et suppression explicite des clés."""

import streamlit as st

from app.components.lab_session import key_label, lab_store
from app.components.shared import SCENARIOS
from src.lab_store import SavedKey


def _row(key: SavedKey) -> dict:
    return {
        "UUID": key.uuid,
        "Lot": key.batch_id,
        "Clé": key.ordinal + 1,
        "Scénario": SCENARIOS[key.scenario],
        "Créée (UTC)": key.created_at,
        "Bits": key.public.modulus.bit_length(),
        "n": str(key.public.modulus),
        "e": key.public.exponent,
    }


def render_key_catalog(selected: SavedKey) -> None:
    st.subheader("Clés enregistrées")
    st.caption("Catalogue local. La recherche et la comparaison utilisent les paramètres publics.")
    query = (
        st.text_input(
            "Rechercher une clé",
            key="catalog_query",
            placeholder="UUID, scénario, module ou taille",
        )
        .strip()
        .casefold()
    )
    keys = lab_store().list_keys()
    matches = []
    for key in keys:
        row = _row(key)
        if any(query in str(value).casefold() for value in row.values()):
            matches.append(row)
    st.caption(f"{len(matches)} clé(s) sur {len(keys)}.")
    if matches:
        st.dataframe(matches, hide_index=True)

    options = {key.uuid: key for key in keys}
    previous = st.session_state.get("catalog_compare", [])
    surviving = [key_uuid for key_uuid in previous if key_uuid in options]
    if surviving != previous:
        st.session_state["catalog_compare"] = surviving
    compare = st.multiselect(
        "Comparer deux clés",
        tuple(options),
        max_selections=2,
        format_func=lambda uuid: key_label(options[uuid]),
        key="catalog_compare",
    )
    if len(compare) == 2:
        st.table([_row(options[uuid]) for uuid in compare])

    with st.expander("Supprimer la clé sélectionnée"):
        st.write(f"Clé sélectionnée · {selected.uuid}")
        st.caption(
            "Ses chiffrés et ses expériences liées seront supprimés. Les autres clés et les calculs indépendants sont conservés."
        )
        with st.form(f"delete_form_{selected.uuid}"):
            confirmed = st.checkbox(
                "Confirmer la suppression de cette clé", key=f"delete_confirm_{selected.uuid}"
            )
            submitted = st.form_submit_button(
                "Supprimer définitivement", key=f"delete_key_{selected.uuid}"
            )
    if submitted:
        if not confirmed:
            st.warning("Cochez la confirmation pour supprimer cette clé.")
        else:
            lab_store().delete_key(selected)
            st.session_state.pop("lab_selected", None)
            st.session_state["catalog_deleted"] = selected.uuid
            st.rerun()
