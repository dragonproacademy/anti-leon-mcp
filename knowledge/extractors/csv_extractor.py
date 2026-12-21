"""Extração de CSV/TSV com a stdlib (csv).

Um trecho por linha de dados, no formato ``coluna: valor; coluna: valor``
usando o cabeçalho quando ele é detectável; localização registra a linha
física do arquivo e as colunas. Separador detectado por ``csv.Sniffer``
com fallback para ``;``/``,``/tab. Codificação: utf-8-sig, depois latin-1.
"""

from __future__ import annotations

import csv
import io
from pathlib import Path

from ..metadata import (
    STATUS_ERRO,
    STATUS_OK,
    STATUS_SEM_TEXTO,
    Chunk,
    ExtractedDocument,
)


def _ler_texto(path: Path) -> str:
    bruto = path.read_bytes()
    for codificacao in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            return bruto.decode(codificacao)
        except UnicodeDecodeError:
            continue
    return bruto.decode("utf-8", errors="replace")


def extract_csv(path: Path, arquivo_rel: str) -> ExtractedDocument:
    doc = ExtractedDocument(arquivo=arquivo_rel, extensao=path.suffix.lower())
    try:
        texto = _ler_texto(path)
        if not texto.strip():
            doc.status = STATUS_SEM_TEXTO
            return doc
        amostra = texto[:8192]
        try:
            dialeto = csv.Sniffer().sniff(amostra, delimiters=";,\t|")
        except csv.Error:
            class _DialetoFallback(csv.excel):
                delimiter = "\t" if path.suffix.lower() == ".tsv" else (
                    ";" if amostra.count(";") > amostra.count(",") else ","
                )

            dialeto = _DialetoFallback
        try:
            tem_cabecalho = csv.Sniffer().has_header(amostra)
        except csv.Error:
            tem_cabecalho = False

        leitor = csv.reader(io.StringIO(texto), dialect=dialeto)
        linhas = [(leitor.line_num, linha) for linha in leitor]
        if not tem_cabecalho and len(linhas) >= 2:
            # Heurística complementar (o Sniffer falha com ";" + decimais):
            # 1ª linha só com texto e alguma linha seguinte com número.
            def _eh_numero(valor: str) -> bool:
                try:
                    float(valor.replace(".", "").replace(",", ".")
                          if valor.count(",") == 1 else valor)
                    return True
                except ValueError:
                    return False

            primeira = [c.strip() for c in linhas[0][1] if c.strip()]
            if primeira and all(
                any(c.isalpha() for c in celula) and not _eh_numero(celula)
                for celula in primeira
            ) and any(
                _eh_numero(celula.strip())
                for _n, linha in linhas[1:] for celula in linha if celula.strip()
            ):
                tem_cabecalho = True
        # line_num após cada leitura é a linha física final do registro;
        # para registros de uma linha (caso comum) é a própria linha.
        cabecalho: list[str] | None = None
        if tem_cabecalho and linhas:
            cabecalho = [c.strip() for c in linhas[0][1]]
            linhas = linhas[1:]

        for numero_linha, linha in linhas:
            valores = [v.strip() for v in linha]
            if not any(valores):
                continue
            if cabecalho:
                def _nome_coluna(i: int, _cab=cabecalho) -> str:
                    if i < len(_cab) and _cab[i]:
                        return _cab[i]
                    return f"coluna {i + 1}"

                pares = [
                    f"{_nome_coluna(i)}: {valor}"
                    for i, valor in enumerate(valores) if valor
                ]
                colunas = ", ".join(
                    _nome_coluna(i)
                    for i, valor in enumerate(valores) if valor
                )
            else:
                pares = [
                    f"coluna {i + 1}: {valor}"
                    for i, valor in enumerate(valores) if valor
                ]
                colunas = ", ".join(
                    f"coluna {i + 1}" for i, valor in enumerate(valores) if valor
                )
            doc.chunks.append(Chunk(
                texto="; ".join(pares),
                ordem=len(doc.chunks),
                localizacao=f"linha {numero_linha} do CSV (colunas: {colunas})",
            ))
    except Exception as exc:
        doc.status = STATUS_ERRO
        doc.erro = f"{type(exc).__name__}: {exc}"
        doc.chunks = []
        return doc
    doc.status = STATUS_OK if doc.chunks else STATUS_SEM_TEXTO
    return doc
