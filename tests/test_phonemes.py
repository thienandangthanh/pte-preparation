"""Fixed sentences keep their exact pronunciation in US ("a") and UK ("b") English."""
import pytest

NUMBER = "The results were published in 1995."
ACCENT = "The tomato garden schedule was changed on Tuesday."
# "Zylophrix" is in no lexicon, so its phonemes come from the espeak fallback.
UNKNOWN_WORD = "The professor introduced Zylophrix to the laboratory."


@pytest.mark.parametrize(
    ("lang", "sentence", "expected"),
    [
        ("a", NUMBER, "ðə ɹəzˈʌlts wɜɹ pˈʌblɪʃt ɪn nˌIntˈin nˈIndi fˈIv."),
        ("b", NUMBER, "ðə ɹɪzˈʌlts wɜː pˈʌblɪʃt ɪn nˌIntˈiːn nˈInti fˈIv."),
        ("a", ACCENT, "ðə təmˈATO ɡˈɑɹdən skˈɛʤˌul wʌz ʧˈAnʤd ˌɔn tˈuzdˌA."),
        ("b", ACCENT, "ðə təmˈɑːtQ ɡˈɑːdᵊn ʃˈɛdjuːl wɒz ʧˈAnʤd ˌɒn tjˈuːzdA."),
        ("a", UNKNOWN_WORD, "ðə pɹəfˈɛsəɹ ˌɪntɹədˈust zˈIləfɹˌɪks tə ðə lˈæbɹətˌɔɹi."),
        ("b", UNKNOWN_WORD, "ðə pɹəfˈɛsə ˌɪntɹədjˈuːst zˈIləfɹˌɪks tə ðə ləbˈɒɹətəɹi."),
    ],
    ids=["us-number", "uk-number", "us-accent", "uk-accent", "us-unknown", "uk-unknown"],
)
def test_phonemes_are_unchanged(pipelines, lang, sentence, expected):
    phonemes, _ = pipelines[lang].g2p(sentence)
    assert phonemes == expected
