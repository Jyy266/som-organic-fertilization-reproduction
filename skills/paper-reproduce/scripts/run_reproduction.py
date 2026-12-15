from __future__ import annotations

import subprocess
import sys
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[1]
ANALYSIS = REPO_ROOT / "analysis"


def run(command: list[str], *, cwd: Path = REPO_ROOT) -> None:
    print("+", " ".join(str(part) for part in command))
    subprocess.run(command, cwd=str(cwd), check=True)


def dependencies_available(python: str) -> bool:
    check = (
        "import numpy, pandas, scipy, statsmodels, matplotlib, "
        "scikit_posthocs, fitz"
    )
    result = subprocess.run(
        [python, "-c", check],
        cwd=str(REPO_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return result.returncode == 0


def prepare_python() -> str:
    candidates = []
    if sys.executable:
        candidates.append(sys.executable)
    candidates.append(str(REPO_ROOT / ".venv" / "Scripts" / "python.exe"))
    for candidate in candidates:
        if Path(candidate).exists() and dependencies_available(candidate):
            return candidate

    venv = REPO_ROOT / ".venv"
    if not (venv / "Scripts" / "python.exe").exists():
        run([sys.executable, "-m", "venv", str(venv)])
    python = str(venv / "Scripts" / "python.exe")
    run([python, "-m", "pip", "install", "-r", str(ANALYSIS / "requirements.txt")])
    if not dependencies_available(python):
        raise RuntimeError("Project dependencies could not be installed.")
    return python


def main() -> int:
    if not (REPO_ROOT / "paper" / "magid-2025.pdf").exists():
        raise FileNotFoundError(
            f"Required paper PDF is missing: {REPO_ROOT / 'paper' / 'magid-2025.pdf'}"
        )
    python = prepare_python()
    for script in [
        "extract_sources.py",
        "analyze.py",
        "build_site.py",
        "validate_outputs.py",
    ]:
        run([python, str(ANALYSIS / script)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
