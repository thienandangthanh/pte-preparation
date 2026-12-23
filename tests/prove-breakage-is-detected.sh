#!/usr/bin/env bash
# Shows that the suite fails when a dependency misbehaves, not only when it is missing.
#
# Each fault patches one library function. A fault counts as detected only when the named
# test fails on an assertion; errors and crashes do not count. The same tests also run
# without a fault and must pass, so the failure can only come from the fault.
set -uo pipefail
cd "$(dirname "$0")/.."

logs=$(mktemp -d)
trap 'rm -rf "$logs"' EXIT

run_tests() { # <log name> <pytest arguments...>
  local name=$1; shift
  PYTHONPATH=tests/breakage PYTHONDONTWRITEBYTECODE=1 COLUMNS=400 \
    uv run --frozen --with pytest==9.0.2 pytest -rfE --tb=short -p no:cacheprovider "$@" \
    > "$logs/$name" 2>&1
}

# fault plugin | test that must fail
faults=(
  "shadowed_package|tests/test_lockfile_and_imports.py::test_running_versions_are_the_locked_versions"
  "wrong_phonemes|tests/test_phonemes.py::test_phonemes_are_unchanged[us-number]"
  "silent_synthesis|tests/test_speech.py::test_voice_produces_speech[af_heart]"
  "wrong_sample_rate|tests/test_audio_files.py::test_mp3_decodes_to_the_same_length"
)

targets=()
for entry in "${faults[@]}"; do
  target=${entry#*|}
  targets+=("$target")
  run_tests "${entry%%|*}" -p "${entry%%|*}" "$target" &
done
run_tests control "${targets[@]}" &
control=$!
status=0
if wait "$control"; then
  echo "control: the same ${#targets[@]} tests pass without a fault"
else
  echo "control: FAILED without any fault, so nothing is proven"
  cat "$logs/control"
  status=1
fi
wait

for entry in "${faults[@]}"; do
  fault=${entry%%|*} target=${entry#*|}
  # The summary line reads "FAILED <test> - <reason>".
  line=$(grep -F "FAILED $target - " "$logs/$fault" | head -n 1)
  reason=${line#*" - "}
  if [[ $reason == assert* || $reason == AssertionError* ]]; then
    echo "$fault: detected by $target ($reason)"
  else
    echo "$fault: NOT detected by $target"
    tail -n 40 "$logs/$fault"
    status=1
  fi
done
exit "$status"
