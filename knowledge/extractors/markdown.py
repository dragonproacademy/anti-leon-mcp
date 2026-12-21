"""Extração de Markdown (e base compartilhada para texto puro).

Reconhece:
- frontmatter simples (titulo/autor/ano/editora/isbn);
- headings ``#``..``######`` como seção (caminho hierárquico);
- marcadores de página ``<!-- página N -->`` (aceita "pagina" sem acento);
- blocos separados por linha em branco como trechos pesquisáveis.

O texto retornado é sempre o original, com acentos.
"""

from __future__ import annotations

import re
from pathlib import Path

from ..metadata import (
    PAGINA_MARCADOR,
    STATUS_OK,
    STATUS_SEM_TEXTO,
    Chunk,
    DocumentMetadata,
    ExtractedDocument,
    parse_frontmatter,
)

_RE_PAGINA = re.compile(r"<!--\s*p[aá]gina\s+(\d+)\s*-->", re.IGNORECASE)
_RE_HEADING_MD = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
# Heading heurístico de texto puro: linha curta toda em maiúsculas ou
# "Capítulo 3 ..."/"CAPÍTULO 3 ..." (só usado quando markdown=False).
_RE_HEADING_TXT = re.compile(
    r"^(cap[ií]tulo|parte|se[cç][aã]o|art\.?|t[ií]tulo)\s+[\divxlcIVXLC]+\b.*$",
    re.IGNORECASE,
)
_MAX_TRECHO = 1600


def _ler_texto(path: Path) -> str:
    bruto = path.read_bytes()
    for codificacao in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            return bruto.decode(codificacao)
        except UnicodeDecodeError:
            continue
    return bruto.decode("utf-8", errors="replace")


def _dividir_bloco(texto: str) -> list[str]:
    """Divide bloco longo em pedaços <= _MAX_TRECHO, cortando em espaços."""
    if len(texto) <= _MAX_TRECHO:
        return [texto]
    pedacos, resto = [], texto
    while len(resto) > _MAX_TRECHO:
        corte = resto.rfind(" ", 0, _MAX_TRECHO)
        if corte < _MAX_TRECHO // 2:
            corte = _MAX_TRECHO
        pedacos.append(resto[:corte].strip())
        resto = resto[corte:].strip()
    if resto:
        pedacos.append(resto)
    return [p for p in pedacos if p]


def parse_marked_text(
    texto_bruto: str, *, markdown: bool
) -> tuple[DocumentMetadata, list[Chunk]]:
    """Núcleo compartilhado Markdown/texto: metadados + trechos localizados."""
    meta, texto = parse_frontmatter(texto_bruto)
    chunks: list[Chunk] = []
    pagina: int | None = None
    headings: dict[int, str] = {}
    bloco: list[str] = []
    bloco_pagina: int | None = None
    bloco_secao: str | None = None

    def secao_atual() -> str | None:
        if not headings:
            return None
        return " > ".join(headings[n] for n in sorted(headings))

    def fechar_bloco() -> None:
        nonlocal bloco
        conteudo = "\n".join(bloco).strip()
        bloco = []
        if not conteudo:
            return
        for pedaco in _dividir_bloco(conteudo):
            chunks.append(Chunk(
                texto=pedaco,
                ordem=len(chunks),
                pagina=bloco_pagina,
                pagina_tipo=PAGINA_MARCADOR if bloco_pagina is not None else None,
                secao=bloco_secao,
            ))

    for linha in texto.splitlines():
        m_pagina = _RE_PAGINA.search(linha)
        if m_pagina:
            fechar_bloco()
            pagina = int(m_pagina.group(1))
            resto = _RE_PAGINA.sub("", linha).strip()
            if resto:
                bloco, bloco_pagina, bloco_secao = [resto], pagina, secao_atual()
            continue

        titulo_heading: tuple[int, str] | None = None
        if markdown:
            m = _RE_HEADING_MD.match(linha.strip())
            if m:
                titulo_heading = (len(m.group(1)), m.group(2).strip())
        else:
            limpa = linha.strip()
            if limpa and len(limpa) <= 90 and (
                _RE_HEADING_TXT.match(limpa)
                or (limpa.isupper() and any(c.isalpha() for c in limpa))
            ):
                titulo_heading = (1, limpa)

        if titulo_heading:
            fechar_bloco()
            nivel, titulo = titulo_heading
            headings = {n: t for n, t in headings.items() if n < nivel}
            headings[nivel] = titulo
            if nivel == 1 and not meta.titulo:
                meta.titulo = titulo
                if not meta.fonte_metadados:
                    meta.fonte_metadados = "primeiro título do arquivo"
            # O próprio heading vira trecho pesquisável, com sua seção.
            chunks.append(Chunk(
                texto=titulo,
                ordem=len(chunks),
                pagina=pagina,
                pagina_tipo=PAGINA_MARCADOR if pagina is not None else None,
                secao=secao_atual(),
            ))
            continue

        if not linha.strip():
            fechar_bloco()
            continue

        if not bloco:
            bloco_pagina, bloco_secao = pagina, secao_atual()
        bloco.append(linha.rstrip())

    fechar_bloco()
    return meta, chunks


def extract_markdown(path: Path, arquivo_rel: str) -> ExtractedDocument:
    doc = ExtractedDocument(arquivo=arquivo_rel, extensao=path.suffix.lower())
    texto = _ler_texto(path)
    doc.metadata, doc.chunks = parse_marked_text(texto, markdown=True)
    doc.status = STATUS_OK if doc.chunks else STATUS_SEM_TEXTO
    return doc
