"""Real files arrive through the Hugging Face client.

An empty cache is essential: a cached copy would hide breakage in the networking packages.
"""
import json
import os
import subprocess
import sys

# Runs in a new process because huggingface_hub reads HF_HOME when it is imported.
DOWNLOAD = """
import json
from huggingface_hub import hf_hub_download
print(json.dumps([hf_hub_download("hexgrad/Kokoro-82M", name)
                  for name in ("config.json", "voices/af_heart.pt")]))
"""


def test_model_files_download_into_an_empty_cache(tmp_path):
    import torch

    cache = tmp_path / "empty-hf-home"
    # Drop every setting that could redirect the cache, the server or offline mode.
    env = {k: v for k, v in os.environ.items() if not k.startswith(("HF_", "HUGGINGFACE_"))}
    result = subprocess.run(
        [sys.executable, "-c", DOWNLOAD], env=env | {"HF_HOME": str(cache)},
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr

    config_path, voice_path = json.loads(result.stdout.splitlines()[-1])
    assert config_path.startswith(str(cache)) and voice_path.startswith(str(cache))
    with open(config_path, encoding="utf-8") as f:
        assert json.load(f)["vocab"]
    voice = torch.load(voice_path, map_location="cpu", weights_only=True)
    assert voice.shape[-1] == 256
    assert torch.isfinite(voice).all()
