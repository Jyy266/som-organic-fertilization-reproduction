from __future__ import annotations

import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent

runpy.run_path(str(HERE / "extract_sources.py"), run_name="__main__")
runpy.run_path(str(HERE / "analyze.py"), run_name="__main__")
runpy.run_path(str(HERE / "build_site.py"), run_name="__main__")
runpy.run_path(str(HERE / "validate_outputs.py"), run_name="__main__")
