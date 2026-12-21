"""Extração de DOCX via python-docx.

Parágrafos na ordem do documento, títulos (estilos Heading/Título) como
seção e tabelas linha a linha (``celula | celula``). DOCX não tem página
fixa (depende da renderização): página fica ``None``, nunca inventada.
Título/autor só das propriedades centrais do arquivo, se existirem.
"""

from __future__ import annotations

import re
from pathlib import Path

from ..metadata import (
    STATUS_ERRO,
    STATUS_OK,
    STATUS_SEM_TEXTO,
    Chunk,
    ExtractedDocument,
)
from .markdown import _dividir_bloco

_RE_NIVEL_TITULO = re.compile(r"(?:heading|t[ií]tulo)\s*(\d+)", re.IGNORECASE)


def extract_docx(path: Path, arquivo_rel: str) -> ExtractedDocument:
    doc = ExtractedDocument(arquivo=arquivo_rel, extensao=".docx")
    try:
        from docx import Document
        from docx.table import Table
        from docx.text.paragraph import Paragraph

        documento = Document(str(path))
        props = documento.core_properties
        titulo = (props.title or "").strip() or None
        autor = (props.author or "").strip() or None
        if titulo or autor:
            doc.metadata.titulo = titulo
            doc.metadata.autor = autor
            doc.metadata.fonte_metadados = "propriedades centrais do DOCX"

        headings: dict[int, str] = {}

        def secao_atual() -> str | None:
            if not headings:
                return None
            return " > ".join(headings[n] for n in sorted(headings))

        def adicionar(texto: str, localizacao: str | None = None) -> None:
            for pedaco in _dividir_bloco(texto.strip()):
                doc.chunks.append(Chunk(
                    texto=pedaco,
                    ordem=len(doc.chunks),
                    pagina=None,  # DOCX não tem paginação própria
                    pagina_tipo=None,
                    secao=secao_atual(),
                    localizacao=localizacao,
                ))

        # Percorre o corpo na ordem real (parágrafos e tabelas intercalados).
        for filho in documento.element.body.iterchildren():
            if filho.tag.endswith("}p"):
                paragrafo = Paragraph(filho, documento)
                texto = paragrafo.text.strip()
                if not texto:
                    continue
                estilo = (paragrafo.style.name if paragrafo.style else "") or ""
                m = _RE_NIVEL_TITULO.search(estilo)
                if m or estilo.lower() in ("title", "título"):
                    nivel = int(m.group(1)) if m else 1
                    headings = {n: t for n, t in headings.items() if n < nivel}
                    headings[nivel] = texto
                    if nivel == 1 and not doc.metadata.titulo:
                        doc.metadata.titulo = texto
                        if not doc.metadata.fonte_metadados:
                            doc.metadata.fonte_metadados = "primeiro título do arquivo"
                adicionar(texto)
            elif filho.tag.endswith("}tbl"):
                tabela = Table(filho, documento)
                for i, linha in enumerate(tabela.rows, start=1):
                    celulas = [c.text.strip() for c in linha.cells]
                    if any(celulas):
                        adicionar(
                            " | ".join(celulas),
                            localizacao=f"tabela, linha {i}",
                        )
    except Exception as exc:
        doc.status = STATUS_ERRO
        doc.erro = f"{type(exc).__name__}: {exc}"
        doc.chunks = []
        return doc
    doc.status = STATUS_OK if doc.chunks else STATUS_SEM_TEXTO
    return doc
