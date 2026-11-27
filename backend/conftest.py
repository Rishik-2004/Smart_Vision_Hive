"""Test setup: load torch before paddle (Windows DLL conflict, WinError 127)."""
try:
    import torch  # noqa: F401
except Exception:
    pass
