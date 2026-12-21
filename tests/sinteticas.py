"""Fixtures sintéticas geradas em runtime (TEST-001).

Clone limpo não contém binários de fixture: PDF/DOCX/XLSX são gerados
aqui, em diretório temporário, com bibliotecas já declaradas em
``requirements.txt`` (``python-docx``, ``openpyxl``) e escrita manual
mínima de PDF válido. As fixtures textuais versionadas (.md/.txt/.csv)
são copiadas; qualquer binário presente localmente em
``fixtures/knowledge_base/`` é IGNORADO de propósito, para a suíte
nunca depender dele.
"""

from __future__ import annotations

import shutil
from pathlib import Path

FIXTURES_TEXTO = Path(__file__).resolve().parent / "fixtures" / "knowledge_base"

# Só texto puro é copiado do repositório; o resto é gerado abaixo.
EXTENSOES_TEXTO = {".md", ".markdown", ".txt", ".csv", ".tsv"}


def _pdf_minimo(texto: str | None) -> bytes:
    """PDF 1.4 válido de 1 página; ``texto=None`` gera página sem texto."""
    objetos: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    ]
    if texto is None:
        objetos.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>"
        )
    else:
        # Texto ASCII simples (sem acentos) para não exigir encoding extra.
        conteudo = f"BT /F1 14 Tf 72 760 Td ({texto}) Tj ET".encode("ascii")
        objetos.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>"
        )
        objetos.append(
            b"<< /Length %d >>\nstream\n%s\nendstream"
            % (len(conteudo), conteudo)
        )
        objetos.append(
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
        )

    saida = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = []
    for numero, corpo in enumerate(objetos, start=1):
        offsets.append(len(saida))
        saida += b"%d 0 obj\n%s\nendobj\n" % (numero, corpo)
    xref = len(saida)
    saida += b"xref\n0 %d\n" % (len(objetos) + 1)
    saida += b"0000000000 65535 f \n"
    for offset in offsets:
        saida += b"%010d 00000 n \n" % offset
    saida += (
        b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"
        % (len(objetos) + 1, xref)
    )
    return bytes(saida)


def _gerar_docx(destino: Path) -> None:
    from docx import Document

    doc = Document()
    doc.core_properties.author = "Autor Sintético DOCX"
    doc.core_properties.title = "Parecer Sintético"
    doc.add_heading("Parecer Sintético", level=1)
    doc.add_heading("Análise", level=2)
    doc.add_paragraph(
        "A compensação tributária sintética exige crédito líquido e certo."
    )
    tabela = doc.add_table(rows=2, cols=2)
    tabela.rows[0].cells[0].text = "Tributo"
    tabela.rows[0].cells[1].text = "Valor sintético"
    tabela.rows[1].cells[0].text = "CBS sintética"
    tabela.rows[1].cells[1].text = "123"
    doc.save(destino)


def _gerar_xlsx(destino: Path) -> None:
    from openpyxl import Workbook

    wb = Workbook()
    resumo = wb.active
    resumo.title = "Resumo"
    resumo["A1"] = "Receita sintética"
    resumo["B1"] = 1000
    resumo["A2"] = "Imposto sintético"
    resumo["B2"] = "=B1*0.1"  # fórmula sem valor em cache (openpyxl não calcula)
    detalhes = wb.create_sheet("Detalhes")
    detalhes["A1"] = "Alíquota sintética de IBS"
    detalhes["B1"] = 0.177
    wb.save(destino)


def gerar_binarios_sinteticos(base: Path) -> None:
    """Gera PDF (com/sem texto e inválido), DOCX e XLSX dentro de ``base``."""
    base.mkdir(parents=True, exist_ok=True)
    (base / "com-texto.pdf").write_bytes(
        _pdf_minimo("Elisao fiscal sintetica em PDF com texto")
    )
    (base / "sem-texto.pdf").write_bytes(_pdf_minimo(None))
    (base / "invalido.pdf").write_bytes(
        b"isto nao e um PDF de verdade, e apenas texto sintetico\n"
    )
    _gerar_docx(base / "parecer-sintetico.docx")
    _gerar_xlsx(base / "simulador-sintetico.xlsx")


def montar_biblioteca_sintetica(destino: Path) -> Path:
    """Monta biblioteca sintética completa em ``destino`` e a devolve.

    Copia apenas as fixtures textuais versionadas (recursivo) e gera os
    binários em runtime. Nunca lê a ``knowledge_base/`` real.
    """
    destino.mkdir(parents=True, exist_ok=True)
    for origem in sorted(FIXTURES_TEXTO.rglob("*")):
        if not origem.is_file() or origem.is_symlink():
            continue
        if origem.suffix.lower() not in EXTENSOES_TEXTO:
            continue  # binário local: ignorado, será gerado abaixo
        alvo = destino / origem.relative_to(FIXTURES_TEXTO)
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origem, alvo)
    gerar_binarios_sinteticos(destino)
    return destino
