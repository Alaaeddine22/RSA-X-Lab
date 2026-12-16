import json
import sqlite3
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from random import Random
from uuid import UUID

import pytest

from src.lab_store import LaboratoryStore, storage_directory
from src.models import Scenario
from src.rsa.decryption import decrypt_oaep, decrypt_text
from src.rsa.encryption import encrypt_oaep, encrypt_text
from src.rsa.keygen import generate_reference, generate_toy
from src.storage_crypto import StorageError


def _batch(store, scenario=Scenario.SMALL_MODULUS, bits=24):
    keys = generate_toy(scenario, bits, choose=Random(bits).randrange)
    return store.save_batch(scenario, keys, elapsed_ns=100)


def test_multiple_keys_and_ciphertext_versions_survive_a_new_store_and_process(tmp_path):
    store = LaboratoryStore(tmp_path)
    keys = [_batch(store, bits=bits) for bits in (16, 24, 32, 40, 48)]
    assert len({UUID(key.uuid) for key in keys}) == len({key.public.modulus for key in keys}) == 5
    own = keys[0]
    first = store.add_ciphertext(own, encrypt_text("premier", own.public), elapsed_ns=50)
    second = store.add_ciphertext(own, encrypt_text("second", own.public), elapsed_ns=70)
    store.save_decrypted(own, first, "premier", elapsed_ns=30)
    assert store.select(own.uuid)

    reopened = LaboratoryStore(tmp_path)
    assert reopened.active() == own.uuid
    assert [entry.uuid for entry in reopened.list_keys()] == [key.uuid for key in reversed(keys)]
    assert list(reopened.message_versions(own)) == [second, first]
    assert reopened.message(own, first).decrypted == "premier"
    assert (
        decrypt_text(reopened.message(own, second).ciphertext, reopened.material(own)) == "second"
    )
    assert reopened.message(own, second).decrypted is None
    assert len(reopened.observations()) == 8
    assert own.created_at.endswith("+00:00")

    code = """
import json
import sys
from pathlib import Path
from src.lab_store import LaboratoryStore
store = LaboratoryStore(Path(sys.argv[1]))
print(json.dumps([store.active(), len(store.list_keys()), len(store.observations())]))
"""
    result = subprocess.check_output([sys.executable, "-c", code, str(tmp_path)], text=True)
    assert json.loads(result) == [own.uuid, 5, 8]


def test_reference_and_plaintext_are_encrypted_in_sqlite(tmp_path):
    store = LaboratoryStore(tmp_path)
    reference = generate_reference()
    saved = store.save_batch(Scenario.SECURE_REFERENCE, (reference,))
    plaintext = "texte privé identifiable"
    message_id = store.add_ciphertext(saved, encrypt_oaep(plaintext, reference))
    store.save_decrypted(saved, message_id, plaintext)
    with closing(sqlite3.connect(store.database)) as connection:
        token = connection.execute("SELECT private_data FROM laboratory_keys").fetchone()[0]
        ciphertext, cleartext = connection.execute(
            "SELECT ciphertext, decrypted FROM messages"
        ).fetchone()
    assert (
        token.startswith(b"gAAAA")
        and ciphertext.startswith(b"gAAAA")
        and cleartext.startswith(b"gAAAA")
    )
    assert b"BEGIN PRIVATE KEY" not in store.database.read_bytes()
    assert plaintext.encode() not in store.database.read_bytes()
    opened = LaboratoryStore(tmp_path)
    message = opened.message(saved, message_id)
    assert message.decrypted == plaintext
    assert decrypt_oaep(message.ciphertext, opened.material(saved)) == plaintext


def test_delete_leaves_sibling_batches_and_standalone_experiments(tmp_path):
    store = LaboratoryStore(tmp_path)
    first = _batch(store, Scenario.SHARED_PRIME)
    sibling = store.batch_keys(first.batch_id)[1]
    unrelated = _batch(store, bits=32)
    obsolete = store.add_ciphertext(first, (1, 2), elapsed_ns=10)
    remaining = store.add_ciphertext(sibling, (3,), elapsed_ns=20)
    store.save_calculation(first, "relations", {"valid": True}, "RSA", 100, "Vérifié")
    store.record(
        "Euclide",
        200,
        "PGCD = 6",
        scope="Arithmétique interactive",
        details={"steps": ["48 = 18 × 2 + 12"]},
    )
    assert store.select(first.uuid) and store.delete_key(first)
    assert not store.delete_key(first) and not store.select(first.uuid)
    assert store.active() is None
    assert store.batch_keys(first.batch_id) == [sibling]
    assert store.list_keys() == [unrelated, sibling]
    assert store.message(sibling, remaining).ciphertext == (3,)
    with pytest.raises(StorageError, match="message"):
        store.message(first, obsolete)
    with pytest.raises(StorageError, match="supprimée"):
        store.material(first)
    with pytest.raises(StorageError, match="message"):
        store.save_decrypted(sibling, obsolete, "erreur")
    assert store.result(first, "relations") is None
    rows = store.observations()
    assert {row["key_uuid"] for row in rows} == {None, sibling.uuid}
    standalone = next(row for row in rows if row["operation"] == "Euclide")
    assert store.standalone_details(standalone["experiment_id"]) == {"steps": ["48 = 18 × 2 + 12"]}
    assert store.standalone_details(999) is None
    assert store.delete_key(sibling)
    assert sorted(row["operation"] for row in store.observations()) == [
        "Euclide",
        "Génération des clés",
    ]


def test_first_open_concurrency_uses_one_protection_key(tmp_path):
    def write(bits):
        store = LaboratoryStore(tmp_path)
        return _batch(store, bits=bits)

    with ThreadPoolExecutor(max_workers=4) as pool:
        saved = list(pool.map(write, (16, 24, 32, 40)))
    reopened = LaboratoryStore(tmp_path)
    assert len(reopened.list_keys()) == 4
    assert all(reopened.material(key).public == key.public for key in saved)


def test_missing_or_invalid_protection_key_fail_closed(tmp_path):
    store = LaboratoryStore(tmp_path)
    saved = _batch(store)
    path = tmp_path / "storage.key"
    original = path.read_bytes()
    path.unlink()
    with pytest.raises(StorageError, match="absente"):
        LaboratoryStore(tmp_path)
    assert not path.exists()
    path.write_bytes(b"invalid")
    with pytest.raises(StorageError, match="ouvrir"):
        LaboratoryStore(tmp_path)
    path.write_bytes(original)
    with closing(sqlite3.connect(store.database)) as connection, connection:
        connection.execute(
            "UPDATE laboratory_keys SET private_data = ? WHERE uuid = ?", (b"bad", saved.uuid)
        )
    with pytest.raises(StorageError, match="illisible"):
        LaboratoryStore(tmp_path).material(saved)


def test_default_paths_and_private_details_boundary(monkeypatch, tmp_path):
    monkeypatch.delenv("RSA_X_LAB_STORAGE_DIR")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert storage_directory() == tmp_path / "RSA-X-Lab"
    monkeypatch.delenv("LOCALAPPDATA")
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    assert storage_directory() == tmp_path / "rsa-x-lab"
    store = LaboratoryStore(tmp_path / "db")
    key = _batch(store)
    with pytest.raises(ValueError, match="privées"):
        store.record("RSA", 30, "Résultat", selected=key, scope="Clé", details={"steps": []})
    with pytest.raises(ValueError, match="Lot"):
        store.save_batch(Scenario.SMALL_MODULUS, ())
