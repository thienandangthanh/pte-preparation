"""soundfile writes WAV data and ffmpeg turns it into an MP3 that decodes correctly."""
import numpy as np
import pytest
import soundfile as sf

from audio_checks import SAMPLE_RATE, SENTENCE, assert_speech_mp3, decode, probe


@pytest.fixture(scope="module")
def speech(script, pipelines):
    return script.synthesize(pipelines["a"], SENTENCE, "af_heart", speed=1.0)


def test_wav_round_trip(speech, tmp_path):
    path = tmp_path / "speech.wav"
    sf.write(path, speech, SAMPLE_RATE)

    # ffmpeg reads the file too: soundfile alone could write and read the same mistake.
    assert int(probe(path)["sample_rate"]) == SAMPLE_RATE
    restored, rate = sf.read(path, dtype="float32")
    assert rate == SAMPLE_RATE
    one_step_of_16_bit = 1 / 32768
    np.testing.assert_allclose(restored, speech, atol=one_step_of_16_bit)
    np.testing.assert_allclose(decode(path), speech, atol=one_step_of_16_bit)


def test_mp3_decodes_to_the_same_length(script, speech, tmp_path):
    path = tmp_path / "speech.mp3"
    script.write_mp3(speech, path)

    decoded = assert_speech_mp3(path)
    assert len(decoded) / SAMPLE_RATE == pytest.approx(len(speech) / SAMPLE_RATE, abs=0.1)
