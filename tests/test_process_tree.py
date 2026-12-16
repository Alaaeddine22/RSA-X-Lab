import sqlite3
import sys
from contextlib import closing
from time import monotonic, sleep

import psutil
import pytest

from src.execution import ExecutionStatus, run_process
from src.lab_store import LaboratoryStore, storage_directory

_CHILD = """
import os
import sys
from pathlib import Path
from time import sleep

Path(sys.argv[1]).write_text(str(os.getpid()), encoding="ascii")
while True:
    sleep(1)
"""
_PARENT = """
import subprocess
import sys
from pathlib import Path
from time import sleep

subprocess.Popen(
    [sys.executable, "-c", sys.argv[1], sys.argv[2]],
    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
while not Path(sys.argv[2]).exists():
    sleep(0.01)
if sys.argv[3] == "wait":
    sleep(20)
print("terminé")
"""


def assert_stopped(pid):
    end = monotonic() + 3
    while monotonic() < end:
        try:
            if psutil.Process(pid).status() == psutil.STATUS_ZOMBIE:
                return
        except psutil.NoSuchProcess:
            return
        sleep(0.02)
    pytest.fail("Le processus descendant est toujours actif.")


@pytest.mark.parametrize(
    "mode,status", [("exit", ExecutionStatus.COMPLETED), ("wait", ExecutionStatus.DEADLINE)]
)
def test_descendants_are_stopped_after_normal_exit_or_deadline(tmp_path, mode, status):
    marker = tmp_path / "descendant.pid"
    result = run_process(
        (sys.executable, "-X", "utf8", "-c", _PARENT, _CHILD, str(marker), mode),
        deadline_ms=3000,
    )
    assert result.status is status
    if status is ExecutionStatus.COMPLETED:
        assert result.output.strip() == "terminé"
    assert_stopped(int(marker.read_text(encoding="ascii")))


def test_sqlite_keeps_prior_results_after_interruption(tmp_path):
    store = LaboratoryStore(storage_directory())
    store.record_challenge("Initial", True, 0)
    previous = store.challenge_history()
    ready = tmp_path / "transaction-started"
    code = """
import sqlite3
import sys
from pathlib import Path
from time import sleep
connection = sqlite3.connect(sys.argv[1])
connection.execute("BEGIN IMMEDIATE")
connection.execute("UPDATE challenge_attempts SET correct = 0")
Path(sys.argv[2]).touch()
sleep(20)
connection.commit()
"""
    result = run_process(
        (sys.executable, "-c", code, str(store.database), str(ready)),
        deadline_ms=2000,
    )
    assert result.status is ExecutionStatus.DEADLINE and ready.exists()
    reopened = LaboratoryStore(storage_directory())
    assert reopened.challenge_history() == previous
    with closing(sqlite3.connect(reopened.database)) as connection:
        assert connection.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    reopened.record_challenge("Suivant", True, 0)
    assert len(reopened.challenge_history()) == 2
