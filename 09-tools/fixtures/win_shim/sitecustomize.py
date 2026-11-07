"""Carries win_compat's patches into every child Python of the gate chain on Windows.

workspace-harness.py and test-validators.py put this folder on PYTHONPATH on Windows only. Python
imports `sitecustomize` by itself at startup, so one file covers every tool a fixture spawns.
Must stay import-safe and silent: a child's stdout is often the thing under test.
"""
import importlib.util
import os
import sys

if os.name == "nt":
    _path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "win_compat.py")
    _spec = importlib.util.spec_from_file_location("win_compat", _path)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["win_compat"] = _mod
    _spec.loader.exec_module(_mod)
    _mod.apply_patches()
