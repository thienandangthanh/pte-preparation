"""Shared fixtures: the project's own script and real Kokoro pipelines on CPU."""
import os

# Must be set before torch is imported, so a machine with a GPU behaves like CI.
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import importlib.util
import sys
from pathlib import Path

import pytest

# Show the compared values when an assertion in the shared helpers fails.
pytest.register_assert_rewrite("audio_checks")

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def script():
    """`generate-audio.py` as a module; its hyphen rules out a plain import."""
    spec = importlib.util.spec_from_file_location("generate_audio", ROOT / "generate-audio.py")
    module = importlib.util.module_from_spec(spec)
    # Loading a file by path caches bytecode next to it, in the repository root.
    previous, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


@pytest.fixture(scope="session")
def pipelines():
    """One pipeline per accent, built the way the script builds them."""
    from kokoro import KPipeline

    return {lang: KPipeline(lang_code=lang, device="cpu") for lang in "ab"}
