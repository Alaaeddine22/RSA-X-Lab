"""Lecture des relations de la clé détenue et du chiffrement de session."""

from dataclasses import asdict
from time import perf_counter_ns

import streamlit as st

from app.components.lab_session import (
    choose_experiment,
    choose_lab_key,
    lab_store,
    saved_message,
    selected_result,
    show_key_context,
    show_public_parameters,
)
from app.components.workflow_panel import render_workflow
from src.config import ROOT
from src.education import rsa_vector_example
from src.models import RSAKeyPair, RSAPrivateKey, Scenario
from src.rsa.decryption import decrypt_text
from src.rsa.validation import check_pair
from src.workflow import latest_search, matches_source

st.title("Calculs RSA")
st.caption(
    "Démonstration pédagogique · relations RSA avec des facteurs et un exposant privés connus."
)
st.info(
    "Les contrôles habituels utilisent la clé détenue. Une validation séparée sur facteurs calculés est disponible en bas pour les petites clés pédagogiques."
)
st.caption(
    "Exercice indépendant. Le vecteur fournit p, q et d. La vérification compare leur produit, l’inverse modulaire et les messages attendus."
)
st.latex(r"\varphi(n)=(p-1)(q-1),\qquad ed\equiv1\pmod{\varphi(n)}")
st.latex(r"C=M^e\bmod n,\qquad M=C^d\bmod n")
with st.expander("Vérifier le vecteur pédagogique publié"):
    result = rsa_vector_example()
    key = result.pair
    st.caption(
        "Le vecteur fournit n, e, p, q, d, le message et ses valeurs attendues. Les lignes ci-dessous affichent les relations recalculées."
    )
    st.latex(rf"{key.public.modulus}={key.private.p}\cdot{key.private.q}")
    st.latex(
        rf"\varphi(n)={result.totient},\quad {key.public.exponent}\cdot"
        rf"{key.private.exponent}\equiv1\pmod{{{result.totient}}}"
    )
    st.latex(rf"M={result.message},\quad C={result.ciphertext},\quad M'={result.decrypted}")
    if result.valid:
        st.success(f"Relations vérifiées. Chiffré de référence : {result.expected_ciphertext}.")
    else:
        st.error("Le calcul diffère du vecteur publié.")

selected = choose_lab_key("calculations")
if selected is None:
    st.info("Générez une clé pédagogique pour examiner ses calculs.")
    st.page_link(ROOT / "app/pages/01_RSA_Generator.py", label="Ouvrir le générateur")
    st.stop()

st.subheader("Clé du laboratoire")
show_key_context(selected)
show_public_parameters(selected.public)
st.caption("n et e · paramètres publics issus de la génération de cette clé.")
experiment = choose_experiment(selected, "calculations")
if selected.scenario is not Scenario.SECURE_REFERENCE:
    store = lab_store()
    if experiment is None and st.button(
        "Vérifier les relations de la clé", key="verify_selected_key"
    ):
        pair = store.material(selected)
        start = perf_counter_ns()
        verification = check_pair(pair)
        valid = verification.valid
        elapsed = perf_counter_ns() - start
        summary = (
            "Relations de la clé vérifiées." if valid else "Les relations RSA ne sont pas valides."
        )
        store.save_calculation(
            selected,
            "relations",
            {"valid": valid, "summary": summary, **asdict(verification)},
            "Vérification des relations RSA",
            elapsed,
            summary,
        )
    if relations := selected_result(selected, experiment, "relations"):
        st.caption("Validation enregistrée avec les paramètres privés déjà générés.")
        if relations["valid"]:
            st.success(relations["summary"])
        else:
            st.error(relations["summary"])
        for label, field in (
            ("Décomposition du module vérifiée", "decomposition_valid"),
            ("Primalité de p et q confirmée", "prime_factors_confirmed"),
            ("Facteurs distincts", "factors_distinct"),
            ("Relation d’inversion vérifiée", "inverse_valid"),
        ):
            if relations.get(field) is not None:
                st.write(f"{label} · {'oui' if relations[field] else 'non'}.")
    if st.checkbox(
        "Vérifier les paramètres privés déjà générés", key=f"private_calculations_{selected.uuid}"
    ):
        pair = store.material(selected)
        p, q, d = pair.private.p, pair.private.q, pair.private.exponent
        totient = (p - 1) * (q - 1)
        st.caption(
            "p, q et d · paramètres privés déjà générés et protégés dans SQLite. "
            "Le produit, le totient et le reste de l’inversion sont calculés ici."
        )
        st.code(
            f"p = {p}\nq = {q}\np × q = {p * q}\nφ(n) = {totient}\nd = {d}\n"
            f"e × d mod φ(n) = {(pair.public.exponent * d) % totient}",
            language=None,
            wrap_lines=True,
        )
else:
    st.info(
        "La référence OAEP affiche uniquement ses paramètres publics et ses messages de session."
    )

message = saved_message(selected, "calculations", experiment)
if message:
    st.subheader("Blocs chiffrés")
    st.caption("Chiffré enregistré lors de l’opération de chiffrement de ce message.")
    ciphertext = message.ciphertext
    st.code(
        ciphertext.hex() if isinstance(ciphertext, bytes) else str(ciphertext),
        language=None,
        wrap_lines=True,
    )
    if message.decrypted is not None:
        st.subheader("Message déchiffré")
        st.caption("Déchiffrement enregistré avec la clé détenue par le laboratoire.")
        st.text(message.decrypted)
        with st.form(f"verify_message_{selected.uuid}_{message.id}"):
            expected = st.text_input("Texte de référence", max_chars=256)
            verify = st.form_submit_button("Vérifier le déchiffrement")
        if verify:
            if expected == message.decrypted:
                st.success("Le texte de référence correspond au déchiffrement enregistré.")
            else:
                st.error("Le texte de référence diffère du déchiffrement enregistré.")

# Keep historical snapshots separate from the active search and its current message.
st.subheader("Validation indépendante de la recherche pédagogique")
if selected.public.modulus.bit_length() in (16, 24):
    store = lab_store()
    if experiment is not None:
        saved_validation = store.experiment_result(
            selected, experiment["experiment_id"], "classroom_validation"
        )
        if saved_validation is None:
            st.info("Cette observation ne contient pas de validation RSA indépendante.")
        else:
            st.caption("Résultat historique en lecture seule.")
    else:
        source = latest_search(store, selected)
        factor_data = source[1] if source else None
        saved_validation = None
        if factor_data and factor_data.get("factors"):
            from src.classroom_experiment import validate_classroom_parameters

            st.caption(f"Recherche source : observation n° {source[0]} · {factor_data['method']}")
            if st.button("Valider avec les facteurs calculés", key="classroom_validate"):
                begin = perf_counter_ns()
                try:
                    validated = validate_classroom_parameters(
                        selected.public, tuple(factor_data["factors"])
                    )
                    validated["factor_observation_id"] = source[0]
                    if message is not None and isinstance(message.ciphertext, tuple):
                        derived = RSAKeyPair(
                            selected.public,
                            RSAPrivateKey(validated["p"], validated["q"], validated["d"]),
                        )
                        decoded = decrypt_text(message.ciphertext, derived)
                        validated["message_id"] = message.id
                        validated["decoded_text"] = decoded
                        validated["message_matches"] = (
                            None if message.decrypted is None else decoded == message.decrypted
                        )
                        if validated["message_matches"] is False:
                            validated["valid"] = False
                except ValueError as error:
                    st.error(str(error))
                else:
                    store.save_calculation(
                        selected,
                        "classroom_validation",
                        validated,
                        "Validation RSA · facteurs calculés",
                        perf_counter_ns() - begin,
                        "Vecteur de cours validé" if validated["valid"] else "Vecteur non validé",
                        message_id=validated.get("message_id"),
                    )
            candidate = store.result(selected, "classroom_validation")
            if matches_source(candidate, source):
                if candidate.get("message_id") == (message.id if message else None):
                    saved_validation = candidate
                else:
                    st.info(
                        "Un autre message a été validé. Validez le message actuellement sélectionné."
                    )
            elif candidate:
                st.info(
                    "Une validation antérieure existe. Relancez la validation pour cette nouvelle recherche."
                )
        else:
            st.info(
                "Lancez d’abord une recherche réussie dans Audit des clés → Clé du laboratoire."
            )
    if saved_validation:
        (st.success if saved_validation["valid"] else st.error)(
            "Le vecteur indépendant est validé."
            if saved_validation["valid"]
            else "Le vecteur ne correspond pas."
        )
        if source_id := saved_validation.get("factor_observation_id"):
            st.caption(f"Validation issue de l’observation n° {source_id}.")
        else:
            st.caption("Validation historique : identifiant de recherche non enregistré.")
        st.code(
            f"φ(n) = {saved_validation['phi']}\nd = {saved_validation['d']}\n"
            f"Vecteur indépendant : {saved_validation['witness']} → {saved_validation['cipher']} → {saved_validation['decoded']}",
            language=None,
        )
        if saved_validation.get("decoded_text") is not None:
            st.write("Message du laboratoire déchiffré avec les paramètres recalculés")
            st.text(saved_validation["decoded_text"])
            match = saved_validation.get("message_matches")
            if match is True:
                st.success("Correspond au déchiffrement témoin enregistré.")
            elif match is False:
                st.error("Diffère du déchiffrement témoin enregistré.")
            else:
                st.caption("Aucun déchiffrement témoin disponible pour comparaison.")
else:
    st.info("Validation indépendante limitée aux petites clés pédagogiques de 16 et 24 bits.")

render_workflow(selected)
