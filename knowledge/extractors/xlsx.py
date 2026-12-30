"""Extração de XLSX/XLSM via openpyxl (somente leitura, sem macros).

- Um trecho por linha não vazia de cada aba, com localização
  ``aba 'X', linha N`` e seção = nome da aba.
- Fórmula e valor são distinguidos: célula com fórmula aparece como
  ``B2: =SOMA(...) [valor em cache: 3]`` ou ``[sem valor em cache]``
  (o openpyxl não calcula fórmulas; nada é recalculado nem inventado).
- Macros nunca são executadas (``keep_vba=False``); em .xlsm isso é
  registrado na localização do primeiro trecho da aba.
- Título/autor só das propriedades do arquivo, se existirem.
"""

from __future__ import annotations

from pathlib import Path

from ..metadata import (
    STATUS_ERRO,
    STATUS_OK,
    STATUS_SEM_TEXTO,
    Chunk,
    ExtractedDocument,
)


def _formatar_valor(valor) -> str:
    if valor is None:
        return ""
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor).strip()


def extract_xlsx(path: Path, arquivo_rel: str) -> ExtractedDocument:
    doc = ExtractedDocument(arquivo=arquivo_rel, extensao=path.suffix.lower())
    try:
        from openpyxl import load_workbook

        # Duas leituras: fórmulas como escritas e valores em cache.
        wb_formulas = load_workbook(
            str(path), read_only=True, data_only=False, keep_vba=False
        )
        wb_valores = load_workbook(
            str(path), read_only=True, data_only=True, keep_vba=False
        )
        try:
            props = wb_formulas.properties
            titulo = (getattr(props, "title", None) or "").strip() or None
            autor = (getattr(props, "creator", None) or "").strip() or None
            if titulo or autor:
                doc.metadata.titulo = titulo
                doc.metadata.autor = autor
                doc.metadata.fonte_metadados = "propriedades do arquivo XLSX"

            tem_macro = path.suffix.lower() == ".xlsm"
            for nome_aba in wb_formulas.sheetnames:
                aba_f = wb_formulas[nome_aba]
                aba_v = wb_valores[nome_aba]
                # Valores em fluxo, linha a linha junto com as fórmulas
                # (achado 7): nada de guardar a aba inteira na memória.
                iter_v = iter(aba_v.iter_rows()) if aba_v.max_row else iter(())
                linha_v_atual = next(iter_v, ())
                primeira_da_aba = True
                for linha in aba_f.iter_rows():
                    numero_atual = linha[0].row if linha else None
                    while (
                        linha_v_atual
                        and numero_atual is not None
                        and linha_v_atual[0].row < numero_atual
                    ):
                        linha_v_atual = next(iter_v, ())
                    celulas: list[str] = []
                    numero_linha = None
                    for celula in linha:
                        valor = celula.value
                        if valor is None or (isinstance(valor, str) and not valor.strip()):
                            continue
                        numero_linha = celula.row
                        if isinstance(valor, str) and valor.startswith("="):
                            cache = None
                            linha_v = (
                                linha_v_atual
                                if linha_v_atual
                                and linha_v_atual[0].row == celula.row
                                else ()
                            )
                            for celula_v in linha_v:
                                if celula_v.column == celula.column:
                                    cache = celula_v.value
                                    break
                            if cache is None:
                                celulas.append(
                                    f"{celula.coordinate}: {valor} [sem valor em cache]"
                                )
                            else:
                                celulas.append(
                                    f"{celula.coordinate}: {valor} "
                                    f"[valor em cache: {_formatar_valor(cache)}]"
                                )
                        else:
                            celulas.append(
                                f"{celula.coordinate}: {_formatar_valor(valor)}"
                            )
                    if not celulas or numero_linha is None:
                        continue
                    localizacao = f"aba '{nome_aba}', linha {numero_linha}"
                    if tem_macro and primeira_da_aba:
                        localizacao += " (arquivo .xlsm; macros não executadas)"
                    primeira_da_aba = False
                    doc.chunks.append(Chunk(
                        texto="; ".join(celulas),
                        ordem=len(doc.chunks),
                        secao=nome_aba,
                        localizacao=localizacao,
                    ))
        finally:
            wb_formulas.close()
            wb_valores.close()
    except Exception as exc:
        doc.status = STATUS_ERRO
        doc.erro = f"{type(exc).__name__}: {exc}"
        doc.chunks = []
        return doc
    doc.status = STATUS_OK if doc.chunks else STATUS_SEM_TEXTO
    return doc
