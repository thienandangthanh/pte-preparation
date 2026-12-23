"""Real Kokoro synthesis on CPU gives valid, audible speech of plausible length."""
import numpy as np
import pytest

from audio_checks import BASELINE_SAMPLES, SENTENCE, SILENCE_RMS, rms


def test_every_script_voice_has_a_baseline(script):
    """A voice added to the script must also be added to the synthesis test."""
    assert set(script.DEFAULT_VOICES) == set(BASELINE_SAMPLES)


@pytest.mark.parametrize("voice", BASELINE_SAMPLES)
def test_voice_produces_speech(script, pipelines, voice):
    audio = script.synthesize(pipelines[voice[0]], SENTENCE, voice, speed=1.0)

    assert isinstance(audio, np.ndarray)
    assert audio.dtype == np.float32
    assert audio.ndim == 1
    assert np.isfinite(audio).all()
    assert np.abs(audio).max() <= 1.05
    assert rms(audio) > SILENCE_RMS, "synthesis returned silence"
    assert len(audio) == pytest.approx(BASELINE_SAMPLES[voice], rel=0.10)


def test_lower_speed_gives_longer_audio(script, pipelines):
    normal = script.synthesize(pipelines["a"], SENTENCE, "af_heart", speed=1.0)
    slow = script.synthesize(pipelines["a"], SENTENCE, "af_heart", speed=0.8)
    assert len(slow) > len(normal)
