"""Shared core of ClipIt and its tools."""

__version__ = "0.2.0"

from . import legacy as _legacy

_legacy.adopt_env()    # SMTV_X still works when CLIPIT_X is not set (legacy.py)
