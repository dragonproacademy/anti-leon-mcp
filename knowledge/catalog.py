"""Catálogo da biblioteca: contagens, formatos, falhas e duplicidades.

Duplicidade é apenas CANDIDATA (mesmo checksum SHA-256): o catálogo
reporta e nunca apaga, move ou altera arquivo algum.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

from .citations import partial_reference
from .extractors import SUPPORTED_EXTENSIONS, scan_all_files, scan_library
from .indexer import build_index, load_documents, resolve_paths


def catalog(base_dir=None, index_path=None, *, atualizar_indice: bool = True) -> dict:
    """Cataloga a biblioteca (atualizando o índice incremental, por padrão).

    Retorno: ``total_arquivos`` (todos sob a base), ``total_suportados``,
    ``por_extensao``, ``pesquisaveis`` (contagem), ``sem_texto``,
    ``falhas``, ``duplicidades_candidatas`` (grupos por checksum),
    ``ignorados`` (symlinks não seguidos), ``nao_suportados`` e
    ``documentos`` (resumo + referência parcial de cada um).
    """
    base, indice = resolve_paths(base_dir, index_path)
    estatisticas = None
    if atualizar_indice:
        estatisticas = build_index(base, indice)
    documentos = load_documents(indice)

    todos = scan_all_files(base)
    por_extensao = Counter(
        (p.suffix.lower() or "(sem extensão)") for p in todos
    )
    nao_suportados = sorted(
        p.relative_to(base).as_posix()
        for p in todos
        if p.suffix.lower() not in SUPPORTED_EXTENSIONS
    )
    _arquivos, ignorados = scan_library(base)

    por_checksum: dict[str, list[str]] = defaultdict(list)
    for doc in documentos:
        if doc.get("checksum"):
            por_checksum[doc["checksum"]].append(doc["arquivo"])
    duplicidades = [
        {"checksum": checksum, "arquivos": sorted(arquivos)}
        for checksum, arquivos in sorted(por_checksum.items())
        if len(arquivos) > 1
    ]

    for doc in documentos:
        doc["referencia_parcial"] = partial_reference(doc)

    return {
        "base_dir": str(base),
        "index_path": str(indice),
        "total_arquivos": len(todos),
        "total_suportados": len(documentos),
        "por_extensao": dict(sorted(por_extensao.items())),
        "pesquisaveis": sum(1 for d in documentos if d["pesquisavel"]),
        "sem_texto": [d["arquivo"] for d in documentos if d["status"] == "sem_texto"],
        "falhas": [
            {"arquivo": d["arquivo"], "erro": d["erro"]}
            for d in documentos if d["status"] == "erro"
        ],
        "duplicidades_candidatas": duplicidades,
        "ignorados": ignorados,
        "nao_suportados": nao_suportados,
        "documentos": documentos,
        "indexacao": estatisticas,
    }
