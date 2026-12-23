"""Fault: misaki returns a slightly wrong vowel. Loaded only by prove-breakage-is-detected.sh."""


def pytest_sessionstart(session):
    from misaki.en import G2P

    original = G2P.__call__

    def wrong_vowel(self, *args, **kwargs):
        phonemes, tokens = original(self, *args, **kwargs)
        for token in tokens:
            token.phonemes = token.phonemes and token.phonemes.replace("ʌ", "ɑ")
        return phonemes.replace("ʌ", "ɑ"), tokens

    G2P.__call__ = wrong_vowel
