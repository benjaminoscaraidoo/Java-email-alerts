"""Launch using the dependencies installed alongside this project."""

import runpy
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder / ".packages"))
runpy.run_path(str(folder / "generate_qr.py"), run_name="__main__")
