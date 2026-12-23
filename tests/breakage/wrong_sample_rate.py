"""Fault: soundfile records half the sample rate. Loaded only by prove-breakage-is-detected.sh."""


def pytest_sessionstart(session):
    import soundfile

    original = soundfile.write

    def half_rate(file, data, samplerate, *args, **kwargs):
        return original(file, data, samplerate // 2, *args, **kwargs)

    soundfile.write = half_rate
