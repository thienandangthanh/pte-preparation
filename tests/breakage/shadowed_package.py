"""Fault: a package outside the lockfile hides a locked one. Loaded only by prove-breakage-is-detected.sh."""
import sys
import tempfile
from pathlib import Path


def pytest_sessionstart(session):
    session.config.shadow = tempfile.TemporaryDirectory()
    info = Path(session.config.shadow.name, "urllib3-0.0.1.dist-info")
    info.mkdir()
    (info / "METADATA").write_text("Metadata-Version: 2.1\nName: urllib3\nVersion: 0.0.1\n")
    sys.path.insert(0, session.config.shadow.name)
