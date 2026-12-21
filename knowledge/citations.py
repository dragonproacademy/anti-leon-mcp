"""Citações e referências bibliográficas parciais — sem inventar nada.

A citação de um trecho traz arquivo + página (distinguindo marcador
``<!-- página N -->`` de página física de PDF) ou seção/localização.
A referência parcial lista só o que é conhecido; o que falta aparece como
``AUTOR NÃO IDENTIFICADO`` / ``ANO NÃO IDENTIFICADO`` etc. Não é ABNT
completa e não finge ser: é o máximo que os metadados permitem afirmar.
"""

from __future__ import annotations

from .metadata import (
    PAGINA_FISICA_PDF,
    PAGINA_MARCADOR,
    DocumentMetadata,
)


def _meta_de(resultado: dict) -> DocumentMetadata:
    return DocumentMetadata(
        titulo=resultado.get("titulo"),
        autor=resultado.get("autor"),
        ano=resultado.get("ano"),
        editora=resultado.get("editora"),
        isbn=resultado.get("isbn"),
        fonte_metadados=resultado.get("fonte_metadados"),
    )


def format_location(resultado: dict) -> str:
    """Localização legível: página (com origem), seção e/ou aba/linha."""
    partes: list[str] = []
    pagina = resultado.get("pagina")
    if pagina is not None:
        if resultado.get("pagina_tipo") == PAGINA_MARCADOR:
            partes.append(f"p. {pagina} (marcador de página do arquivo)")
        elif resultado.get("pagina_tipo") == PAGINA_FISICA_PDF:
            partes.append(f"p. física {pagina} do PDF")
        else:
            partes.append(f"p. {pagina}")
    if resultado.get("secao"):
        partes.append(f"seção: {resultado['secao']}")
    if resultado.get("localizacao"):
        partes.append(str(resultado["localizacao"]))
    return "; ".join(partes) if partes else "sem página/seção identificada no arquivo"


def format_citation(resultado: dict) -> str:
    """Citação de um resultado de busca (dict de ``search_library``)."""
    meta = _meta_de(resultado).exibicao()
    arquivo = resultado.get("arquivo") or "ARQUIVO NÃO IDENTIFICADO"
    return (
        f"{meta['autor']}. {meta['titulo']}. "
        f"Arquivo: {arquivo}, {format_location(resultado)}."
    )


def format_citations(resultados: list[dict]) -> list[str]:
    """Citações de vários resultados, na ordem recebida."""
    return [format_citation(r) for r in resultados]


def partial_reference(documento: dict) -> str:
    """Referência bibliográfica parcial de um documento do catálogo.

    Só entram campos conhecidos; ausências são marcadas explicitamente.
    Formato propositalmente simples — não é uma referência ABNT completa.
    """
    meta = _meta_de(documento)
    exib = meta.exibicao()
    partes = [f"{exib['autor']}. {exib['titulo']}."]
    if meta.editora:
        partes.append(f"{meta.editora}.")
    else:
        partes.append(f"{exib['editora']}.")
    partes.append(f"{exib['ano']}.")
    if meta.isbn:
        partes.append(f"ISBN {meta.isbn}.")
    if documento.get("arquivo"):
        partes.append(f"Arquivo na biblioteca: {documento['arquivo']}.")
    partes.append("(referência parcial — metadados limitados ao arquivo/INDEX.md)")
    return " ".join(partes)
