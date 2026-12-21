"""Despacho de extração por extensão e varredura segura da base.

Segurança: a varredura é recursiva, mas nunca segue symlink que escape da
base (arquivo ou diretório); links internos também são ignorados para não
duplicar conteúdo. Arquivos ignorados são reportados, nunca apagados.
"""

from __future__ import annotations

import os
from pathlib import Path

from ..metadata import STATUS_ERRO, ExtractedDocument, sha256_file
from .csv_extractor import extract_csv
from .docx import extract_docx
from .markdown import extract_markdown
from .pdf import extract_pdf
from .text import extract_text
from .xlsx import extract_xlsx

EXTRACTORS = {
    ".md": extract_markdown,
    ".markdown": extract_markdown,
    ".txt": extract_text,
    ".pdf": extract_pdf,
    ".docx": extract_docx,
    ".xlsx": extract_xlsx,
    ".xlsm": extract_xlsx,
    ".csv": extract_csv,
    ".tsv": extract_csv,
}

SUPPORTED_EXTENSIONS = frozenset(EXTRACTORS)


def scan_library(base_dir: Path) -> tuple[list[Path], list[dict]]:
    """Lista arquivos suportados sob ``base_dir`` (recursivo).

    Devolve ``(arquivos, ignorados)``; ignorados traz dicts
    ``{"arquivo": rel, "motivo": ...}`` para symlinks e afins.
    Extensões não suportadas simplesmente não entram (o catálogo as conta
    separadamente via :func:`scan_all_files`).
    """
    base = Path(base_dir)
    arquivos: list[Path] = []
    ignorados: list[dict] = []
    if not base.is_dir():
        return arquivos, ignorados
    base_resolvida = base.resolve()
    for raiz, dirs, nomes in os.walk(base, followlinks=False):
        raiz_path = Path(raiz)
        # Não desce em diretórios symlink (internos ou externos).
        dirs_mantidos = []
        for nome_dir in sorted(dirs):
            caminho_dir = raiz_path / nome_dir
            if caminho_dir.is_symlink():
                destino = caminho_dir.resolve()
                motivo = (
                    "symlink de diretório para fora da base (não seguido)"
                    if not destino.is_relative_to(base_resolvida)
                    else "symlink de diretório (não seguido, evita duplicidade)"
                )
                ignorados.append({
                    "arquivo": caminho_dir.relative_to(base).as_posix(),
                    "motivo": motivo,
                })
            else:
                dirs_mantidos.append(nome_dir)
        dirs[:] = dirs_mantidos
        for nome in sorted(nomes):
            caminho = raiz_path / nome
            if caminho.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue
            if caminho.is_symlink():
                destino = caminho.resolve()
                motivo = (
                    "symlink para fora da base (não seguido)"
                    if not destino.is_relative_to(base_resolvida)
                    else "symlink interno (ignorado, evita duplicidade)"
                )
                ignorados.append({
                    "arquivo": caminho.relative_to(base).as_posix(),
                    "motivo": motivo,
                })
                continue
            if not caminho.resolve().is_relative_to(base_resolvida):
                ignorados.append({
                    "arquivo": caminho.relative_to(base).as_posix(),
                    "motivo": "caminho resolvido fora da base (ignorado)",
                })
                continue
            arquivos.append(caminho)
    return sorted(arquivos), ignorados


def scan_all_files(base_dir: Path) -> list[Path]:
    """Todos os arquivos regulares sob a base (sem seguir symlinks)."""
    base = Path(base_dir)
    resultado: list[Path] = []
    if not base.is_dir():
        return resultado
    for raiz, dirs, nomes in os.walk(base, followlinks=False):
        dirs[:] = [d for d in dirs if not (Path(raiz) / d).is_symlink()]
        for nome in nomes:
            caminho = Path(raiz) / nome
            if not caminho.is_symlink() and caminho.is_file():
                resultado.append(caminho)
    return sorted(resultado)


def extract_file(path: Path, base_dir: Path) -> ExtractedDocument:
    """Extrai um arquivo suportado; qualquer falha vira status ``erro``."""
    path = Path(path)
    try:
        rel = path.relative_to(Path(base_dir)).as_posix()
    except ValueError:
        rel = path.name
    extrator = EXTRACTORS.get(path.suffix.lower())
    if extrator is None:
        doc = ExtractedDocument(arquivo=rel, extensao=path.suffix.lower())
        doc.status = STATUS_ERRO
        doc.erro = f"extensão não suportada: {path.suffix}"
        return doc
    try:
        doc = extrator(path, rel)
    except Exception as exc:  # extratores já tratam; isto é rede de segurança
        doc = ExtractedDocument(arquivo=rel, extensao=path.suffix.lower())
        doc.status = STATUS_ERRO
        doc.erro = f"{type(exc).__name__}: {exc}"
    try:
        stat = path.stat()
        doc.tamanho = stat.st_size
        doc.mtime_ns = stat.st_mtime_ns
        doc.checksum = sha256_file(path)
    except OSError as exc:
        doc.status = STATUS_ERRO
        doc.erro = f"leitura falhou: {exc}"
    return doc
