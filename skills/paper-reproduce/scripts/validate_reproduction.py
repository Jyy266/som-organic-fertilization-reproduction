from __future__ import annotations

import subprocess
import sys
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[1]
VALIDATOR = REPO_ROOT / "analysis" / "validate_outputs.py"

raise SystemExit(
    subprocess.run([sys.executable, str(VALIDATOR)], cwd=str(REPO_ROOT)).returncode
)
