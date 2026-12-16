"""Protection locale des données privées de la base."""

import json
import os
from contextlib import suppress
from pathlib import Path
from tempfile import NamedTemporaryFile

from cryptography.fernet import Fernet, InvalidToken


class StorageError(RuntimeError):
    """Le laboratoire ne peut pas lire ou modifier son stockage."""


def local_cipher(directory: Path, database: Path) -> Fernet:
    path = directory / "storage.key"
    try:
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not path.exists() and not database.exists():
            with NamedTemporaryFile(
                dir=directory, prefix=".storage-", suffix=".tmp", delete=False
            ) as file:
                temporary = Path(file.name)
                try:
                    file.write(Fernet.generate_key())
                    file.flush()
                    os.fsync(file.fileno())
                    file.close()
                    with suppress(FileExistsError):
                        os.link(temporary, path)
                finally:
                    file.close()
                    temporary.unlink(missing_ok=True)
        return Fernet(path.read_bytes())
    except FileNotFoundError as error:
        raise StorageError(
            "La clé de protection locale est absente. Restaurez-la avec la base."
        ) from error
    except (OSError, ValueError) as error:
        raise StorageError("Impossible d’ouvrir la clé de protection locale.") from error


def seal(cipher: Fernet, context: str, value: object) -> bytes:
    return cipher.encrypt(json.dumps([context, value], ensure_ascii=False).encode("utf-8"))


def unseal(cipher: Fernet, context: str, token: bytes):
    try:
        stored_context, value = json.loads(cipher.decrypt(token))
        if stored_context != context:
            raise ValueError
    except (InvalidToken, ValueError, TypeError) as error:
        raise StorageError(
            "Donnée privée illisible. Vérifiez la paire base et clé de protection."
        ) from error
    return value
