import pytest


@pytest.fixture(autouse=True)
def _isolated_cwd(tmp_path, monkeypatch):
    """Run every test in a fresh cwd so the CLI's output files never pollute the
    repo tree or leak between runs."""
    monkeypatch.chdir(tmp_path)
