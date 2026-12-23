"""Helpers that inspect audio with ffmpeg, independently of the Python packages under test."""
import json
import subprocess
from pathlib import Path

import numpy as np

SAMPLE_RATE = 24000
SENTENCE = "The results were published in 1995."

# Samples produced for SENTENCE at speed 1.0 by the lockfile on `main`. Lengths repeat
# exactly between runs; waveform bytes do not, so audio is never compared by hash.
BASELINE_SAMPLES = {
    "af_heart": 76200,
    "am_michael": 88800,
    "bf_emma": 81600,
    "bm_george": 90000,
    "af_bella": 83400,
    "am_adam": 79800,
}
# Baseline voices measure between 0.044 and 0.077.
SILENCE_RMS = 0.02


def rms(audio: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(audio, dtype=np.float64))))


def probe(path: Path) -> dict:
    """Return ffprobe's description of the only stream in `path`."""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    (stream,) = json.loads(result.stdout)["streams"]
    return stream


def decode(path: Path) -> np.ndarray:
    """Decode `path` with ffmpeg at its own rate; `-xerror` turns any decode error into a failure."""
    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "f32le", "pipe:1"],
        capture_output=True, check=True,
    )
    return np.frombuffer(result.stdout, dtype="<f4")


def assert_speech_mp3(path: Path) -> np.ndarray:
    """Check that `path` is a mono 24 kHz MP3 that decodes to audible sound."""
    stream = probe(path)
    assert stream["codec_name"] == "mp3"
    assert int(stream["sample_rate"]) == SAMPLE_RATE
    assert stream["channels"] == 1
    audio = decode(path)
    assert rms(audio) > SILENCE_RMS, "decoded MP3 is silent"
    return audio
