"""Biblioteca de conhecimento do ANTI LEON (``knowledge_base/``).

API pública para o ``server.py`` importar depois — importar este pacote
NÃO indexa nada nem toca a base; indexação só acontece ao chamar
``build_index``/``search_library``/``catalog`` explicitamente.

Funções principais:
- ``search_library(termo, limite=10, base_dir=None, index_path=None,
  *, extensoes=None, documento=None, atualizar_indice=True) -> list[dict]``
- ``build_index(base_dir=None, index_path=None, *, rebuild=False,
  usar_fts5=True) -> dict``
- ``catalog(base_dir=None, index_path=None, *,
  atualizar_indice=True) -> dict``
- ``integrity_report(base_dir=None, inventory_path=None) -> dict``
- ``pesquisar_semantico(consulta, limite=5, base_dir=None,
  index_path=None, atualizar_indice=True) -> list[dict]``
  (TF-IDF/cosseno lexical, não embedding neural)
- ``status_ocr() -> dict`` (detecção graciosa; OCR completo em
  ``knowledge.ocr.extrair_texto_ocr_pdf``)
- ``format_citation(resultado) -> str`` /
  ``format_citations(resultados) -> list[str]`` /
  ``partial_reference(documento) -> str``

Padrões: ``base_dir=<projeto>/knowledge_base``,
``index_path=<projeto>/cache/knowledge_index/library.sqlite3``,
``inventory_path=<projeto>/cache/inventario_inicial.sha256``.
"""

from .catalog import catalog
from .citations import format_citation, format_citations, partial_reference
from .indexer import (
    DEFAULT_BASE_DIR,
    DEFAULT_INDEX_PATH,
    DEFAULT_INVENTORY_PATH,
    build_index,
    load_documents,
)
from .integrity import integrity_report, parse_inventory
from .metadata import (
    Chunk,
    DocumentMetadata,
    ExtractedDocument,
    normalize_text,
)
from .ocr import status_ocr
from .ranking import parse_query
from .semantic import pesquisar_semantico
from .search import search_library

__all__ = [
    "search_library",
    "pesquisar_semantico",
    "status_ocr",
    "build_index",
    "catalog",
    "integrity_report",
    "parse_inventory",
    "format_citation",
    "format_citations",
    "partial_reference",
    "load_documents",
    "parse_query",
    "normalize_text",
    "Chunk",
    "DocumentMetadata",
    "ExtractedDocument",
    "DEFAULT_BASE_DIR",
    "DEFAULT_INDEX_PATH",
    "DEFAULT_INVENTORY_PATH",
]
