"""Fault: kokoro returns silence of the right length. Loaded only by prove-breakage-is-detected.sh."""


def pytest_sessionstart(session):
    import torch
    from kokoro import KModel

    original = KModel.forward_with_tokens

    def silent(self, *args, **kwargs):
        audio, durations = original(self, *args, **kwargs)
        return torch.zeros_like(audio), durations

    KModel.forward_with_tokens = silent
