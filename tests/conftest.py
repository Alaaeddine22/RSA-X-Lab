import pytest


@pytest.fixture(autouse=True)
def isolated_laboratory(monkeypatch, tmp_path):
    monkeypatch.setenv("RSA_X_LAB_STORAGE_DIR", str(tmp_path / "persistent-lab"))
