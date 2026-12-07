"""Clean rerun of the sealed evaluation into results/rerun/eval/ (not sealed; calls the sealed worker unchanged).

Run with PYTHONDONTWRITEBYTECODE=1, python -B and PYTHONPYCACHEPREFIX set to an empty directory,
so no cached bytecode is read or written.
"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_eval  # noqa: E402

run_eval.check_seal_or_exit()
run_eval.OUT_DIR = os.path.join(PKG, "results", "rerun", "eval")
run_eval.worker()
