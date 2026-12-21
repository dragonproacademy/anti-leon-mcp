"""Fixtures pytest compartilhadas (TEST-001/TEST-002).

A biblioteca sintética é montada em ``tmp_path`` com binários gerados
em runtime (ver ``sinteticas.py``): clone limpo, sem binário algum no
repositório e sem tocar a ``knowledge_base/`` real, passa na suíte.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_TESTS_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _TESTS_DIR.parent
for _caminho in (_PROJECT_ROOT, _TESTS_DIR):
    if str(_caminho) not in sys.path:
        sys.path.insert(0, str(_caminho))

from sinteticas import montar_biblioteca_sintetica  # noqa: E402


@pytest.fixture()
def biblioteca_sintetica(tmp_path: Path) -> Path:
    """Biblioteca sintética completa (texto versionado + binários gerados)."""
    return montar_biblioteca_sintetica(tmp_path / "knowledge_base")


@pytest.fixture()
def indice_sintetico(tmp_path: Path) -> Path:
    """Caminho do índice FTS5 derivado, fora da biblioteca sintética."""
    return tmp_path / "cache" / "knowledge_index" / "library.sqlite3"
