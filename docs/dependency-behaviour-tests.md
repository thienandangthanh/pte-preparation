# Dependency behaviour tests

Every pull request that changes `uv.lock`, `pyproject.toml`, a Python script, the tests or the workflow
gets a pass/fail check named `audio-pipeline`. It installs that PR's exact `uv.lock` on a GitHub runner and
runs the real audio pipeline with it. The same check runs on `main` after a push that changes any of those
files; a newer push cancels a run still in progress. You can also start it by hand: Actions → "Dependency behaviour
tests" → "Run workflow".

The check only reports. A red check does not block a merge.

It tests the PR's branch as it is, not merged with `main`. A Dependabot branch created before this check
existed has no tests in it yet: comment `@dependabot rebase` on that PR first.

## What is checked

- The lockfile is current, installs unchanged, and the tests run with exactly those versions.
- Fixed sentences give the same phonemes in US and UK English.
- All six voices produce valid, audible speech of the expected length, on CPU.
- soundfile writes a correct WAV, and ffmpeg turns it into an MP3 that decodes correctly.
- `generate-audio.py` runs end to end, skips existing files, and regenerates them with `--force`.
- Real model files download through the Hugging Face client into an empty cache.

## What is not checked

- GPU/CUDA: standard GitHub runners have no GPU.
- How natural the speech sounds. Listen to a few files after a large model or torch update.
- Packages that are installed but never run by the audio pipeline, for example `fsspec` and `setuptools`.
  A green check says only that such an update installs and disturbs nothing else.
- The xlsx and LaTeX scripts, which use no third-party packages.

## Run it locally

You need `uv`, `ffmpeg` and a network connection. The first run downloads about 5 GB.

```bash
uv run --frozen --with pytest==9.0.2 pytest -v tests
```

To confirm that the tests still notice broken dependencies (this makes misaki, kokoro, soundfile and a
transitive package misbehave on purpose):

```bash
bash tests/prove-breakage-is-detected.sh
```

## When a check is red

Open the log and find the first failing test. A failed download step or a network error may be temporary, so
re-run the job once. Any other failure means that the update changed behaviour.

If the change is an intended improvement, listen to the result and then update the baseline in the same PR:

- Phonemes: the expected strings in `tests/test_phonemes.py`. The failure message shows the new string.
- Speech length: `BASELINE_SAMPLES` in `tests/audio_checks.py`. The failure message shows the new length.

Do not widen a tolerance to make an update pass.
