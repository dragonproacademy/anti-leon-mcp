"""Extração de texto puro (.txt).

Mesmos marcadores de página ``<!-- página N -->`` do Markdown; seções são
detectadas por linhas de título (``Capítulo N ...`` ou linha em maiúsculas).
Sem heading reconhecido, a seção fica ``None`` — nunca inventada.
"""

from __future__ import annotations

from pathlib import Path

from ..metadata import STATUS_OK, STATUS_SEM_TEXTO, ExtractedDocument
from .markdown import _ler_texto, parse_marked_text


def extract_text(path: Path, arquivo_rel: str) -> ExtractedDocument:
    doc = ExtractedDocument(arquivo=arquivo_rel, extensao=path.suffix.lower())
    texto = _ler_texto(path)
    doc.metadata, doc.chunks = parse_marked_text(texto, markdown=False)
    doc.status = STATUS_OK if doc.chunks else STATUS_SEM_TEXTO
    return doc
