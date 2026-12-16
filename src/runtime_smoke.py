"""Check the installed runtime in an isolated directory, including child processes."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from src.classroom_experiment import run_classroom, validate_classroom_parameters
from src.classroom_factorization import Method
from src.execution import ExecutionStatus
from src.lab_store import LaboratoryStore, storage_directory
from src.models import Scenario
from src.quantum.metrics import modular_factors
from src.quantum.models import Example, SimulationConfig
from src.quantum.simulator import simulate
from src.rsa.decryption import decrypt_text
from src.rsa.encryption import encrypt_text
from src.rsa.keygen import generate_toy
from src.rsa.validation import audit_generated


def verify_runtime(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="rsa-smoke-", dir=directory) as temporary:
        path = Path(temporary)
        store = LaboratoryStore(path)
        keys = generate_toy(Scenario.SHARED_PRIME, 16)
        assert all(result.valid for result in audit_generated(keys))
        selected = store.save_batch(Scenario.SHARED_PRIME, keys, elapsed_ns=0)
        message = encrypt_text("bonjour", selected.public)
        identifier = store.add_ciphertext(selected, message)
        assert decrypt_text(message, keys[0]) == "bonjour"
        store.save_decrypted(selected, identifier, "bonjour")
        assert LaboratoryStore(path).message(selected, identifier).decrypted == "bonjour"
        print("OK RSA, chiffrement, déchiffrement, audit et SQLite")
        for method in Method:
            result = run_classroom(
                method, selected.public, peer=keys[1].public if method is Method.GCD else None
            ).result
            assert result.status is ExecutionStatus.COMPLETED and result.factors
            assert validate_classroom_parameters(selected.public, result.factors)["valid"]
        print("OK division, Fermat, PGCD, validation indépendante")
        for example, factors in ((Example.FIFTEEN, (3, 5)), (Example.TWENTY_ONE, (3, 7))):
            config = SimulationConfig(example, modular=True)
            simulation = simulate(config)
            assert simulation.status is ExecutionStatus.COMPLETED, simulation.error
            assert modular_factors(example, simulation.counts) == factors
            store.save_quantum(config, simulation)
        assert len(LaboratoryStore(path).quantum_experiments()) == 2
        print("OK Qiskit Aer, deux simulations modulaires et persistance")
        case = store.new_blind_case()
        assert LaboratoryStore(path).blind_cases() == [case]
        assert not store.solved_blind_scenario(case.id)
        print("OK challenge inédit et conservation de son état")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--http", action="store_true", help="Vérifie aussi le serveur local sur 8501."
    )
    args = parser.parse_args()
    if args.http:
        for route in ("/", "/_stcore/health"):
            with urlopen(f"http://127.0.0.1:8501{route}", timeout=10) as response:
                assert response.status == 200
        print("OK HTTP 200, application et santé")
    verify_runtime(storage_directory())


if __name__ == "__main__":
    main()
