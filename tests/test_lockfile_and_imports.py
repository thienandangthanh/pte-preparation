"""The lockfile installs unchanged and the packages the project relies on import."""
import importlib
import importlib.metadata
import subprocess
import tomllib

import pytest

from conftest import ROOT


def test_environment_matches_lockfile():
    """uv accepts `uv.lock` as current and finds nothing to change in the environment."""
    result = subprocess.run(
        ["uv", "sync", "--locked", "--inexact", "--check", "--project", str(ROOT)],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr


def test_running_versions_are_the_locked_versions():
    """No locked package is shadowed, for example by the environment that provides pytest.

    Packages locked for other platforms are absent here; the test above covers completeness.
    """
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    locked = {p["name"]: p["version"] for p in lock["package"] if "registry" in p["source"]}
    running = {}
    for name in locked:
        try:
            running[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            pass
    assert {"kokoro", "numpy", "soundfile"} <= running.keys()
    shadowed = {n: f"locked {locked[n]}, running {v}" for n, v in running.items() if v != locked[n]}
    assert shadowed == {}


@pytest.mark.parametrize(
    "module",
    ["numpy", "soundfile", "torch", "kokoro", "misaki", "spacy", "transformers", "huggingface_hub"],
)
def test_package_imports(module):
    importlib.import_module(module)
