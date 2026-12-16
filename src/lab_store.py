"""Stockage SQLite des clés, messages et observations du laboratoire local."""

import json
import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from src.challenge.blind import BlindCase, create_blind_material, grade_blind
from src.challenge.science import SCIENCE_PREFIX
from src.execution import ExecutionStatus
from src.models import RSAKeyPair, RSAPrivateKey, RSAPublicKey, Scenario
from src.quantum.models import (
    SIMULATOR_MEMORY_MB,
    SIMULATOR_SEED,
    Example,
    SavedExperiment,
    SimulationConfig,
    SimulationResult,
)
from src.rsa.keygen import reference_public
from src.storage_crypto import StorageError, local_cipher, seal, unseal

type KeyMaterial = RSAKeyPair | rsa.RSAPrivateKey
type Ciphertext = bytes | tuple[int, ...]

SCHEMA = """
CREATE TABLE IF NOT EXISTS batches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scenario TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS laboratory_keys (
    uuid TEXT PRIMARY KEY,
    batch_id INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
    ordinal INTEGER NOT NULL,
    modulus TEXT NOT NULL,
    exponent INTEGER NOT NULL,
    private_data BLOB NOT NULL,
    UNIQUE (batch_id, ordinal)
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key_uuid TEXT NOT NULL REFERENCES laboratory_keys(uuid) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    ciphertext BLOB NOT NULL,
    decrypted BLOB
);
CREATE INDEX IF NOT EXISTS messages_by_key ON messages(key_uuid, id);
CREATE TABLE IF NOT EXISTS key_results (
    key_uuid TEXT NOT NULL REFERENCES laboratory_keys(uuid) ON DELETE CASCADE,
    kind TEXT NOT NULL,
    data BLOB NOT NULL,
    PRIMARY KEY(key_uuid, kind)
);
CREATE TABLE IF NOT EXISTS observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id INTEGER REFERENCES batches(id) ON DELETE CASCADE,
    key_uuid TEXT REFERENCES laboratory_keys(uuid) ON DELETE CASCADE,
    operation TEXT NOT NULL,
    scope TEXT NOT NULL,
    bits INTEGER,
    elapsed_ns INTEGER NOT NULL CHECK (elapsed_ns >= 0),
    result TEXT NOT NULL,
    created_at TEXT NOT NULL,
    details TEXT
);
CREATE INDEX IF NOT EXISTS observations_by_key ON observations(key_uuid);
CREATE INDEX IF NOT EXISTS observations_by_batch ON observations(batch_id);
CREATE TABLE IF NOT EXISTS active_key (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    key_uuid TEXT NOT NULL REFERENCES laboratory_keys(uuid) ON DELETE CASCADE
);
"""

# Version 0 is the original persistent catalogue (and the starting point for new databases).
MIGRATION_1 = (
    "ALTER TABLE observations ADD COLUMN status TEXT NOT NULL DEFAULT 'Non classé'",
    "ALTER TABLE observations ADD COLUMN iterations INTEGER CHECK (iterations >= 0)",
    "ALTER TABLE observations ADD COLUMN message_id INTEGER REFERENCES messages(id) ON DELETE SET NULL",
    "ALTER TABLE observations ADD COLUMN protected_result BLOB",
    """CREATE TABLE experiment_selection (
        key_uuid TEXT PRIMARY KEY REFERENCES laboratory_keys(uuid) ON DELETE CASCADE,
        observation_id INTEGER NOT NULL REFERENCES observations(id) ON DELETE CASCADE
    )""",
    """CREATE TABLE challenge_attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        difficulty TEXT NOT NULL,
        correct INTEGER NOT NULL CHECK (correct IN (0, 1)),
        hints INTEGER NOT NULL CHECK (hints >= 0 AND hints <= 2),
        created_at TEXT NOT NULL
    )""",
)

QUANTUM_SCHEMA = """
CREATE TABLE IF NOT EXISTS quantum_experiments (
    uuid TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    config TEXT NOT NULL,
    qubits INTEGER NOT NULL,
    backend TEXT NOT NULL,
    result TEXT NOT NULL
)
"""

BLIND_SCHEMA = """
CREATE TABLE IF NOT EXISTS blind_cases (
    uuid TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    public_data TEXT NOT NULL,
    solution BLOB NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    solved INTEGER NOT NULL DEFAULT 0 CHECK (solved IN (0, 1))
)
"""


KEY_SELECT = """
SELECT k.uuid, k.batch_id, k.ordinal, k.modulus, k.exponent, b.scenario, b.created_at
FROM laboratory_keys k JOIN batches b ON b.id = k.batch_id
"""


def storage_directory() -> Path:
    if directory := os.environ.get("RSA_X_LAB_STORAGE_DIR"):
        return Path(directory).expanduser()
    if local := os.environ.get("LOCALAPPDATA"):
        return Path(local) / "RSA-X-Lab"
    return Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "rsa-x-lab"


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


@dataclass(frozen=True, slots=True)
class SavedKey:
    uuid: str
    batch_id: int
    ordinal: int
    scenario: Scenario
    created_at: str
    public: RSAPublicKey

    @property
    def id(self) -> tuple[int, int]:
        return self.batch_id, self.ordinal


@dataclass(frozen=True, slots=True)
class SavedMessage:
    id: int
    ciphertext: Ciphertext
    decrypted: str | None


def _read_key(row: sqlite3.Row) -> SavedKey:
    return SavedKey(
        row["uuid"],
        row["batch_id"],
        row["ordinal"],
        Scenario(row["scenario"]),
        row["created_at"],
        RSAPublicKey(int(row["modulus"]), row["exponent"]),
    )


class LaboratoryStore:
    def __init__(self, directory: Path):
        self.database = directory / "laboratory.sqlite3"
        self.cipher = local_cipher(directory, self.database)
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                for statement in SCHEMA.strip().rstrip(";").split(";"):
                    connection.execute(statement)
                for statement in MIGRATION_1:
                    connection.execute(statement)
                connection.execute("PRAGMA user_version = 1")
            elif version != 1:
                raise StorageError("Version du catalogue SQLite non prise en charge.")
            # Extension additive. Les autres tables et le contrat de version 1 sont conservés.
            connection.execute(QUANTUM_SCHEMA)
            connection.execute(BLIND_SCHEMA)

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        try:
            with closing(sqlite3.connect(self.database, timeout=10)) as connection, connection:
                connection.row_factory = sqlite3.Row
                connection.execute("PRAGMA foreign_keys = ON")
                connection.execute("PRAGMA secure_delete = ON")
                yield connection
        except sqlite3.Error as error:
            raise StorageError(
                "Échec SQLite. Vérifiez le stockage ou rechargez la liste des clés."
            ) from error

    def _set_active(self, connection: sqlite3.Connection, key_uuid: str) -> None:
        connection.execute(
            "INSERT INTO active_key (id, key_uuid) VALUES (1, ?) "
            "ON CONFLICT(id) DO UPDATE SET key_uuid=excluded.key_uuid",
            (key_uuid,),
        )

    def select(self, key_uuid: str) -> bool:
        with self._connection() as connection:
            return bool(
                connection.execute(
                    "INSERT INTO active_key (id, key_uuid) "
                    "SELECT 1, uuid FROM laboratory_keys WHERE uuid = ? "
                    "ON CONFLICT(id) DO UPDATE SET key_uuid=excluded.key_uuid",
                    (key_uuid,),
                ).rowcount
            )

    def active(self) -> str | None:
        with self._connection() as connection:
            row = connection.execute("SELECT key_uuid FROM active_key WHERE id = 1").fetchone()
        return row["key_uuid"] if row else None

    def active_experiment(self, key: SavedKey) -> int | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT observation_id FROM experiment_selection WHERE key_uuid = ?",
                (key.uuid,),
            ).fetchone()
        return row["observation_id"] if row else None

    def select_experiment(self, key: SavedKey, observation_id: int | None) -> bool:
        with self._connection() as connection:
            if observation_id is None:
                connection.execute(
                    "DELETE FROM experiment_selection WHERE key_uuid = ?", (key.uuid,)
                )
                return True
            return bool(
                connection.execute(
                    """
                INSERT INTO experiment_selection (key_uuid, observation_id)
                SELECT k.uuid, o.id FROM laboratory_keys k JOIN observations o
                    ON o.batch_id = k.batch_id AND (o.key_uuid IS NULL OR o.key_uuid = k.uuid)
                WHERE k.uuid = ? AND o.id = ?
                ON CONFLICT(key_uuid) DO UPDATE SET observation_id = excluded.observation_id
                """,
                    (key.uuid, observation_id),
                ).rowcount
            )

    def save_quantum(self, config: SimulationConfig, result: SimulationResult) -> SavedExperiment:
        experiment = SavedExperiment(
            str(uuid4()),
            _now(),
            config,
            config.qubits,
            {
                "backend": "AerSimulator CPU statevector",
                "seed": SIMULATOR_SEED,
                "memory_limit_mb": SIMULATOR_MEMORY_MB,
                "qiskit_version": version("qiskit"),
                "aer_version": version("qiskit-aer"),
            },
            result,
        )
        with self._connection() as connection:
            connection.execute(
                "INSERT INTO quantum_experiments VALUES (?, ?, ?, ?, ?, ?)",
                (
                    experiment.uuid,
                    experiment.created_at,
                    json.dumps(asdict(config)),
                    experiment.qubits,
                    json.dumps(experiment.backend),
                    json.dumps(asdict(result)),
                ),
            )
        return experiment

    def quantum_experiments(self) -> list[SavedExperiment]:
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM quantum_experiments ORDER BY rowid DESC"
            ).fetchall()
        experiments = []
        for row in rows:
            config = json.loads(row["config"])
            config["example"] = Example(config["example"])
            result = json.loads(row["result"])
            result["status"] = ExecutionStatus(result["status"])
            experiments.append(
                SavedExperiment(
                    row["uuid"],
                    row["created_at"],
                    SimulationConfig(**config),
                    row["qubits"],
                    json.loads(row["backend"]),
                    SimulationResult(**result),
                )
            )
        return experiments

    def new_blind_case(self) -> BlindCase:
        public, solution = create_blind_material()
        identifier = str(uuid4())
        with self._connection() as connection:
            connection.execute(
                "INSERT INTO blind_cases(uuid, created_at, public_data, solution) VALUES (?, ?, ?, ?)",
                (
                    identifier,
                    _now(),
                    json.dumps(public),
                    seal(self.cipher, f"blind/{identifier}", solution),
                ),
            )
        return BlindCase(identifier, **public)

    def blind_cases(self) -> list[BlindCase]:
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT uuid, public_data, attempts, solved FROM blind_cases ORDER BY created_at DESC, rowid DESC"
            ).fetchall()
        return [
            BlindCase(
                row["uuid"],
                **json.loads(row["public_data"]),
                attempts=row["attempts"],
                solved=bool(row["solved"]),
            )
            for row in rows
        ]

    def submit_blind(self, identifier: str, submitted: tuple[str, ...]) -> dict[str, bool]:
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT * FROM blind_cases WHERE uuid = ?", (identifier,)
            ).fetchone()
            if row is None:
                raise ValueError("Défi introuvable.")
            case = BlindCase(identifier, **json.loads(row["public_data"]))
            solution = unseal(self.cipher, f"blind/{identifier}", row["solution"])
            grade = grade_blind(case, solution, submitted)
            connection.execute(
                "UPDATE blind_cases SET attempts = attempts + 1, solved = MAX(solved, ?) WHERE uuid = ?",
                (int(all(grade.values())), identifier),
            )
        return grade

    def solved_blind_scenario(self, identifier: str) -> str | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT solution FROM blind_cases WHERE uuid = ? AND solved = 1", (identifier,)
            ).fetchone()
        if row is None:
            return None
        return unseal(self.cipher, f"blind/{identifier}", row["solution"])["scenario"]

    def record_challenge(self, difficulty: str, correct: bool, hints: int) -> None:
        with self._connection() as connection:
            connection.execute(
                "INSERT INTO challenge_attempts (difficulty, correct, hints, created_at) "
                "VALUES (?, ?, ?, ?)",
                (difficulty, correct, hints, _now()),
            )

    def challenge_history(self, *, scientific: bool = False) -> list[dict]:
        with self._connection() as connection:
            return [
                dict(row)
                for row in connection.execute(
                    "SELECT difficulty, correct, hints, created_at FROM challenge_attempts "
                    "WHERE (substr(difficulty, 1, ?) = ?) = ? ORDER BY id DESC",
                    (len(SCIENCE_PREFIX), SCIENCE_PREFIX, scientific),
                )
            ]

    def save_batch(
        self,
        scenario: Scenario,
        keys: tuple[KeyMaterial, ...],
        *,
        elapsed_ns: int | None = None,
    ) -> SavedKey:
        if not keys:
            raise ValueError("Lot de clés vide.")
        when = _now()
        with self._connection() as connection:
            batch_id = connection.execute(
                "INSERT INTO batches (scenario, created_at) VALUES (?, ?)",
                (scenario.value, when),
            ).lastrowid
            saved = []
            for index, key in enumerate(keys):
                key_uuid = str(uuid4())
                if isinstance(key, RSAKeyPair):
                    public = key.public
                    data = [key.private.p, key.private.q, key.private.exponent]
                else:
                    public = reference_public(key)
                    data = key.private_bytes(
                        serialization.Encoding.PEM,
                        serialization.PrivateFormat.PKCS8,
                        serialization.NoEncryption(),
                    ).decode("ascii")
                connection.execute(
                    "INSERT INTO laboratory_keys VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        key_uuid,
                        batch_id,
                        index,
                        str(public.modulus),
                        public.exponent,
                        seal(self.cipher, key_uuid, data),
                    ),
                )
                saved.append(SavedKey(key_uuid, batch_id, index, scenario, when, public))
            self._set_active(connection, saved[0].uuid)
            if elapsed_ns is not None:
                self._add_observation(
                    connection,
                    "Génération des clés",
                    elapsed_ns,
                    f"{len(keys)} clé(s) créée(s)",
                    selected=saved[0],
                    batch_wide=True,
                    status="Réussi",
                )
        return saved[0]

    def list_keys(self) -> list[SavedKey]:
        with self._connection() as connection:
            rows = connection.execute(
                KEY_SELECT + " ORDER BY k.batch_id DESC, k.ordinal"
            ).fetchall()
        return [_read_key(row) for row in rows]

    def batch_keys(self, batch_id: int) -> list[SavedKey]:
        with self._connection() as connection:
            rows = connection.execute(
                KEY_SELECT + " WHERE k.batch_id = ? ORDER BY k.ordinal",
                (batch_id,),
            ).fetchall()
        return [_read_key(row) for row in rows]

    def material(self, saved: SavedKey) -> KeyMaterial:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT private_data FROM laboratory_keys WHERE uuid = ?",
                (saved.uuid,),
            ).fetchone()
        if row is None:
            raise StorageError("Cette clé a été supprimée. Sélectionnez une autre clé.")
        data = unseal(self.cipher, saved.uuid, row["private_data"])
        if saved.scenario is Scenario.SECURE_REFERENCE:
            key = serialization.load_pem_private_key(data.encode("ascii"), password=None)
            if not isinstance(key, rsa.RSAPrivateKey):
                raise StorageError("Format de clé RSA invalide.")
            return key
        return RSAKeyPair(saved.public, RSAPrivateKey(*data))

    def delete_key(self, saved: SavedKey) -> bool:
        with self._connection() as connection:
            deleted = connection.execute(
                "DELETE FROM laboratory_keys WHERE uuid = ?",
                (saved.uuid,),
            ).rowcount
            connection.execute(
                "DELETE FROM batches WHERE id = ? AND NOT EXISTS "
                "(SELECT 1 FROM laboratory_keys WHERE batch_id = ?)",
                (saved.batch_id, saved.batch_id),
            )
        return bool(deleted)

    def add_ciphertext(
        self,
        key: SavedKey,
        ciphertext: Ciphertext,
        *,
        elapsed_ns: int | None = None,
    ) -> int:
        payload = ciphertext.hex() if isinstance(ciphertext, bytes) else list(ciphertext)
        with self._connection() as connection:
            message_id = connection.execute(
                "INSERT INTO messages(key_uuid, created_at, ciphertext) VALUES (?, ?, ?)",
                (key.uuid, _now(), b""),
            ).lastrowid
            token = seal(self.cipher, f"{key.uuid}/ciphertext/{message_id}", payload)
            connection.execute(
                "UPDATE messages SET ciphertext = ? WHERE id = ?", (token, message_id)
            )
            if elapsed_ns is not None:
                self._add_observation(
                    connection,
                    "Chiffrement",
                    elapsed_ns,
                    "Message chiffré",
                    selected=key,
                    status="Réussi",
                    message_id=message_id,
                )
        return message_id

    def message_versions(self, key: SavedKey) -> dict[int, str]:
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT id, created_at FROM messages WHERE key_uuid = ? ORDER BY id DESC",
                (key.uuid,),
            ).fetchall()
        return {row["id"]: row["created_at"] for row in rows}

    def message(self, key: SavedKey, message_id: int) -> SavedMessage:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM messages WHERE id = ? AND key_uuid = ?",
                (message_id, key.uuid),
            ).fetchone()
        if not row:
            raise StorageError("Ce message n’est plus disponible.")
        value = unseal(self.cipher, f"{key.uuid}/ciphertext/{message_id}", row["ciphertext"])
        text = (
            unseal(self.cipher, f"{key.uuid}/message/{message_id}", row["decrypted"])
            if row["decrypted"] is not None
            else None
        )
        return SavedMessage(
            message_id, bytes.fromhex(value) if isinstance(value, str) else tuple(value), text
        )

    def save_decrypted(
        self,
        key: SavedKey,
        message_id: int,
        plaintext: str,
        *,
        elapsed_ns: int | None = None,
    ) -> None:
        with self._connection() as connection:
            updated = connection.execute(
                "UPDATE messages SET decrypted = ? WHERE id = ? AND key_uuid = ?",
                (
                    seal(self.cipher, f"{key.uuid}/message/{message_id}", plaintext),
                    message_id,
                    key.uuid,
                ),
            ).rowcount
            if not updated:
                raise StorageError("Ce message n’est plus disponible.")
            if elapsed_ns is not None:
                self._add_observation(
                    connection,
                    "Déchiffrement",
                    elapsed_ns,
                    "Message déchiffré",
                    selected=key,
                    status="Réussi",
                    message_id=message_id,
                )

    def _save_result(
        self,
        connection: sqlite3.Connection,
        key: SavedKey,
        kind: str,
        data: dict,
    ) -> None:
        connection.execute(
            "INSERT INTO key_results VALUES (?, ?, ?) "
            "ON CONFLICT(key_uuid, kind) DO UPDATE SET data=excluded.data",
            (key.uuid, kind, seal(self.cipher, f"{key.uuid}/{kind}", data)),
        )

    def save_calculation(
        self,
        key: SavedKey,
        kind: str,
        data: dict,
        operation: str,
        elapsed_ns: int,
        outcome: str,
        *,
        message_id: int | None = None,
    ) -> None:
        with self._connection() as connection:
            self._save_result(connection, key, kind, data)
            self._add_observation(
                connection,
                operation,
                elapsed_ns,
                outcome,
                selected=key,
                status="Réussi" if data.get("valid", data.get("confirmed")) else "Échoué",
                message_id=message_id,
                protected_result={kind: data},
            )

    def save_factor_experiment(
        self,
        key: SavedKey,
        data: dict,
        operation: str,
        elapsed_ns: int,
        status: str,
        iterations: int,
    ) -> None:
        """Persist the trace privately; public observations have no factor values."""
        with self._connection() as connection:
            self._save_result(connection, key, "factor_search", data)
            self._add_observation(
                connection,
                operation,
                elapsed_ns,
                "Décomposition vérifiée" if data.get("factors") else "Aucune décomposition obtenue",
                selected=key,
                scope="Recherche pédagogique · processus",
                status=status,
                iterations=iterations,
                protected_result={"factor_search": data},
            )

    def save_audit(
        self,
        key: SavedKey,
        reports: list[tuple[SavedKey, dict]],
        elapsed_ns: int,
        valid: bool,
    ) -> None:
        with self._connection() as connection:
            for entry, report in reports:
                self._save_result(connection, entry, "audit", report)
            self._add_observation(
                connection,
                "Audit des paramètres",
                elapsed_ns,
                "Relations validées" if valid else "Relations invalides",
                selected=key,
                status="Réussi" if valid else "Échoué",
                protected_result={
                    "audit": next(report for entry, report in reports if entry.uuid == key.uuid)
                },
            )

    def result(self, key: SavedKey, kind: str) -> dict | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT data FROM key_results WHERE key_uuid = ? AND kind = ?",
                (key.uuid, kind),
            ).fetchone()
        return unseal(self.cipher, f"{key.uuid}/{kind}", row["data"]) if row else None

    def experiment_result(self, key: SavedKey, observation_id: int, kind: str) -> dict | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT protected_result FROM observations WHERE id = ? AND key_uuid = ?",
                (observation_id, key.uuid),
            ).fetchone()
        if row and row["protected_result"]:
            return unseal(
                self.cipher, f"{key.uuid}/observation/{observation_id}", row["protected_result"]
            ).get(kind)
        return None

    def _add_observation(
        self,
        connection: sqlite3.Connection,
        operation: str,
        elapsed_ns: int,
        result: str,
        *,
        scope: str = "Clé du laboratoire",
        selected: SavedKey | None = None,
        batch_wide: bool = False,
        operand_bits: int | None = None,
        details: dict | None = None,
        status: str = "Non classé",
        iterations: int | None = None,
        message_id: int | None = None,
        protected_result: dict | None = None,
    ) -> None:
        observation_id = connection.execute(
            "INSERT INTO observations (batch_id, key_uuid, operation, scope, bits, elapsed_ns, "
            "result, created_at, details, status, iterations, message_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                selected.batch_id if selected else None,
                selected.uuid if selected and not batch_wide else None,
                operation,
                scope,
                selected.public.modulus.bit_length() if selected else operand_bits,
                elapsed_ns,
                result,
                _now(),
                json.dumps(details, ensure_ascii=False) if details else None,
                status,
                iterations,
                message_id,
            ),
        ).lastrowid
        if protected_result is not None and selected is not None:
            connection.execute(
                "UPDATE observations SET protected_result = ? WHERE id = ?",
                (
                    seal(
                        self.cipher,
                        f"{selected.uuid}/observation/{observation_id}",
                        protected_result,
                    ),
                    observation_id,
                ),
            )

    def record(
        self,
        operation: str,
        elapsed_ns: int,
        result: str,
        *,
        scope: str,
        selected: SavedKey | None = None,
        batch_wide: bool = False,
        operand_bits: int | None = None,
        details: dict | None = None,
        status: str = "Non classé",
        iterations: int | None = None,
    ) -> None:
        if status not in ("Réussi", "Échoué", "Interrompu", "Non classé"):
            raise ValueError("Statut d’observation invalide.")
        if selected is not None and details is not None:
            raise ValueError("Les traces privées utilisent le stockage protégé par clé.")
        with self._connection() as connection:
            self._add_observation(
                connection,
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

    def observations(self, key: SavedKey | None = None) -> list[dict]:
        condition = "WHERE o.batch_id = ? AND (o.key_uuid IS NULL OR o.key_uuid = ?)" if key else ""
        parameters = (key.batch_id, key.uuid) if key else ()
        with self._connection() as connection:
            rows = connection.execute(
                f"""
                SELECT o.id AS experiment_id, o.operation, o.scope, o.batch_id AS batch, o.key_uuid,
                       k.ordinal + 1 AS key, b.scenario, o.bits, o.elapsed_ns, o.result, o.created_at,
                       o.details IS NOT NULL AS has_trace, o.status, o.iterations, o.message_id
                FROM observations o
                LEFT JOIN laboratory_keys k ON k.uuid = o.key_uuid
                LEFT JOIN batches b ON b.id = o.batch_id
                {condition}
                ORDER BY o.id
            """,
                parameters,
            ).fetchall()
        return [dict(row) for row in rows]

    def standalone_details(self, observation_id: int) -> dict | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT details FROM observations WHERE id = ? AND batch_id IS NULL",
                (observation_id,),
            ).fetchone()
        return json.loads(row["details"]) if row and row["details"] else None
