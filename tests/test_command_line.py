"""`generate-audio.py` runs end to end, skips existing files and regenerates with --force."""
import shutil
import subprocess
import sys

import pytest

from audio_checks import assert_speech_mp3
from conftest import ROOT

CSV = """STT;CODE;SENTENCE
1;#WFD0001;The library opens at nine.
2;#WFD0002;Please submit your essay on Friday.
"""
FILES = ["001-WFD0001.mp3", "002-WFD0002.mp3"]
VOICES = ["af_heart", "bf_emma"]  # one US, one UK


def run_script(csv_path, out_dir, *options):
    result = subprocess.run(
        [sys.executable, str(ROOT / "generate-audio.py"), "--csv", str(csv_path),
         "--out", str(out_dir), "--voices", *VOICES, *options],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "Device: cpu" in result.stdout
    return result.stdout


def snapshot(out_dir):
    return {p.name: (p.stat().st_mtime_ns, p.read_bytes()) for p in out_dir.iterdir()}


@pytest.fixture(scope="module")
def first_run(tmp_path_factory):
    folder = tmp_path_factory.mktemp("command-line")
    csv_path = folder / "sentences.csv"
    csv_path.write_text(CSV, encoding="utf-8")
    out_dir = folder / "audio"
    return csv_path, out_dir, run_script(csv_path, out_dir)


@pytest.fixture
def existing_output(first_run, tmp_path):
    """A private copy of the first run, so the tests below do not depend on their order."""
    csv_path, out_dir, _ = first_run
    return csv_path, shutil.copytree(out_dir, tmp_path / "audio")


def test_first_run_creates_one_mp3_per_row(first_run):
    _, out_dir, output = first_run
    assert "Generated 2, skipped 0, total 2" in output
    assert sorted(p.name for p in out_dir.iterdir()) == FILES
    for name, voice in zip(FILES, VOICES):
        assert f"{name}  ({voice})" in output
        assert_speech_mp3(out_dir / name)


def test_second_run_skips_existing_files(existing_output):
    csv_path, out_dir = existing_output
    before = snapshot(out_dir)
    assert "Generated 0, skipped 2, total 2" in run_script(csv_path, out_dir)
    assert snapshot(out_dir) == before


def test_force_regenerates_existing_files(existing_output):
    csv_path, out_dir = existing_output
    for name in FILES:
        (out_dir / name).write_bytes(b"stale")
    assert "Generated 2, skipped 0, total 2" in run_script(csv_path, out_dir, "--force")
    for name in FILES:
        assert_speech_mp3(out_dir / name)
