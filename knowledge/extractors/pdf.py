"""Extração de PDF via pypdf.

- Página citada é a página FÍSICA do PDF (1-based), marcada como
  ``pagina_tipo="fisica_pdf"`` — distinta do marcador ``<!-- página N -->``
  dos Markdown convertidos e da paginação impressa da obra (não inferida).
- PDF sem texto extraível (ex.: só imagem) -> status ``sem_texto``.
- PDF inválido/corrompido -> status ``erro`` com a mensagem; nunca levanta.
- Título/autor só das propriedades internas do PDF, se existirem.
"""

from __future__ import annotations

from contextlib import suppress
from pathlib import Path

from ..metadata import (
    PAGINA_FISICA_PDF,
    STATUS_ERRO,
    STATUS_OK,
    STATUS_SEM_TEXTO,
    Chunk,
    ExtractedDocument,
)
from .markdown import _dividir_bloco


def extract_pdf(path: Path, arquivo_rel: str) -> ExtractedDocument:
    doc = ExtractedDocument(arquivo=arquivo_rel, extensao=".pdf")
    try:
        import logging

        # PDF inválido vira status "erro"; sem poluir stderr do servidor.
        logging.getLogger("pypdf").setLevel(logging.CRITICAL)
        from pypdf import PdfReader

        leitor = PdfReader(str(path))
        if leitor.is_encrypted:
            # SEC-005/SIM105: tenta só a senha vazia (PDF protegido
            # contra cópia, sem senha de abertura). Falha é esperada
            # p/ PDF com senha real: segue e a extração registra
            # sem_texto/erro — nunca tenta adivinhar senha.
            with suppress(Exception):
                leitor.decrypt("")
        try:
            info = leitor.metadata
        except Exception:
            info = None
        if info:
            titulo = (getattr(info, "title", None) or "").strip() or None
            autor = (getattr(info, "author", None) or "").strip() or None
            if titulo or autor:
                doc.metadata.titulo = titulo
                doc.metadata.autor = autor
                doc.metadata.fonte_metadados = "propriedades internas do PDF"
        for numero, pagina in enumerate(leitor.pages, start=1):
            try:
                texto = pagina.extract_text() or ""
            except Exception:
                texto = ""
            texto = texto.strip()
            if not texto:
                continue
            for bloco in texto.split("\n\n"):
                bloco = bloco.strip()
                if not bloco:
                    continue
                for pedaco in _dividir_bloco(bloco):
                    doc.chunks.append(Chunk(
                        texto=pedaco,
                        ordem=len(doc.chunks),
                        pagina=numero,
                        pagina_tipo=PAGINA_FISICA_PDF,
                    ))
    except Exception as exc:  # PDF inválido não pode derrubar a indexação
        doc.status = STATUS_ERRO
        doc.erro = f"{type(exc).__name__}: {exc}"
        doc.chunks = []
        return doc
    doc.status = STATUS_OK if doc.chunks else STATUS_SEM_TEXTO
    return doc
