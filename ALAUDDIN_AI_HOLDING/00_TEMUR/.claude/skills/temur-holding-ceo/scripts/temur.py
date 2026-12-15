#!/usr/bin/env python3
"""Wrapper: runs the canonical 00_TEMUR/scripts/temur.py (single source of truth)."""
import runpy, sys
from pathlib import Path
real = Path(__file__).resolve().parents[4] / "scripts" / "temur.py"
sys.argv[0] = str(real)
runpy.run_path(str(real), run_name="__main__")
