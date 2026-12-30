"""Busca na biblioteca: sem acentos, multitermo, frase exata, filtros.

- Consulta normalizada (sem acentos/minúsculas); trechos retornados são do
  texto ORIGINAL.
- ``"frase exata"`` entre aspas; termos soltos são todos obrigatórios (AND).
- Usa FTS5 quando o índice tem; sem FTS5 (ou sem índice, com
  ``atualizar_indice=False``) cai para busca textual sobre o texto
  normalizado — mesmo critério, sem depender do FTS5.
- Filtros: ``extensoes`` (ex.: ``[".pdf", "md"]``) e ``documento``
  (trecho do caminho/nome do arquivo, sem acento).
"""

from __future__ import annotations

from pathlib import Path

from .citations import format_citation
from .extractors import extract_file, scan_library
from .indexer import build_index, connect_index, index_has_fts5, resolve_paths
from .metadata import load_index_metadata, normalize_text
from .ranking import make_excerpt, parse_query, rank_results

_CAMPOS = (
    "c.arquivo, c.ordem, c.texto, c.texto_norm, c.secao, c.secao_norm, "
    "c.pagina, c.pagina_tipo, c.localizacao, "
    "d.extensao, d.titulo, d.autor, d.ano, d.editora, d.isbn, d.fonte_metadados"
)


def _normalizar_extensoes(extensoes) -> set[str] | None:
    if not extensoes:
        return None
    resultado = set()
    for ext in extensoes:
        ext = str(ext).lower()
        resultado.add(ext if ext.startswith(".") else f".{ext}")
    return resultado


def _corresponde(texto_norm: str, termos: list[str], frases: list[str]) -> bool:
    return all(f in texto_norm for f in frases) and all(
        t in texto_norm for t in termos
    )


def _finalizar(candidatos: list[dict], termos, frases, limite: int) -> list[dict]:
    candidatos = [
        c for c in candidatos
        if _corresponde(c.get("texto_norm") or "", termos, frases)
    ]
    ordenados = rank_results(candidatos, termos, frases)[:limite]
    resultados = []
    for c in ordenados:
        resultado = {
            "arquivo": c["arquivo"],
            "extensao": c.get("extensao"),
            "titulo": c.get("titulo"),
            "autor": c.get("autor"),
            "ano": c.get("ano"),
            "editora": c.get("editora"),
            "isbn": c.get("isbn"),
            "fonte_metadados": c.get("fonte_metadados"),
            "pagina": c.get("pagina"),
            "pagina_tipo": c.get("pagina_tipo"),
            "secao": c.get("secao"),
            "localizacao": c.get("localizacao"),
            "trecho": make_excerpt(c.get("texto") or "", termos, frases),
            "score": c["score"],
        }
        resultado["citacao"] = format_citation(resultado)
        resultados.append(resultado)
    return resultados


def _buscar_no_indice(indice: Path, termos, frases, limite,
                      extensoes_norm, documento_norm,
                      autor_norm=None) -> list[dict] | None:
    """Busca via SQLite; None se o índice não existe/está vazio de schema."""
    if not indice.is_file():
        return None
    conn = connect_index(indice, criar=False)
    try:
        if not conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='chunks'"
        ).fetchone():
            return None
        teto = max(limite * 30, 200) * (10 if documento_norm else 1)
        filtros_sql: list[str] = []
        params: list = []
        if extensoes_norm:
            filtros_sql.append(
                f"d.extensao IN ({','.join('?' * len(extensoes_norm))})"
            )
            params.extend(sorted(extensoes_norm))
        if autor_norm:
            # Achado 11: autor filtra no SQL, antes do LIMIT — trecho
            # do autor depois do corte não some mais do resultado.
            conn.create_function(
                "norm_texto", 1,
                lambda valor: normalize_text(valor or ""),
            )
            filtros_sql.append("norm_texto(d.autor) LIKE ?")
            params.append(f"%{autor_norm}%")
        # Filtro de documento é aplicado em Python (sem acentos) abaixo.
        where_extra = (" AND " + " AND ".join(filtros_sql)) if filtros_sql else ""

        candidatos: list[dict] = []
        if index_has_fts5(conn):
            partes_fts = [f'"{f}"' for f in frases]
            partes_fts += [f'"{t}"' for t in termos]
            consulta_fts = " AND ".join(partes_fts)
            try:
                # SEC-004: _CAMPOS/where_extra são constantes e
                # placeholders "?"; valores vão como parâmetros ligados.
                linhas = conn.execute(
                    f"SELECT {_CAMPOS} FROM chunks_fts "  # nosec B608
                    "JOIN chunks c ON c.id = chunks_fts.rowid "
                    "JOIN documents d ON d.arquivo = c.arquivo "
                    # Achado 9: bm25 ordena por relevância ANTES do
                    # corte; melhor trecho não fica fora do LIMIT.
                    f"WHERE chunks_fts MATCH ?{where_extra} "
                    "ORDER BY bm25(chunks_fts) LIMIT ?",
                    [consulta_fts, *params, teto],
                ).fetchall()
                candidatos = [dict(linha) for linha in linhas]
            except Exception:
                candidatos = []  # cai para o textual abaixo
        if not candidatos:
            # Fallback textual: LIKE sobre o texto normalizado.
            condicoes, params_like = [], []
            for alvo in frases + termos:
                condicoes.append("c.texto_norm LIKE ?")
                params_like.append(f"%{alvo}%")
            where = " AND ".join(condicoes) if condicoes else "1=1"
            # SEC-004: idem — só constantes/placeholders interpolados;
            # termos e filtros vão como parâmetros ligados.
            linhas = conn.execute(
                f"SELECT {_CAMPOS} FROM chunks c "  # nosec B608
                "JOIN documents d ON d.arquivo = c.arquivo "
                f"WHERE {where}{where_extra} LIMIT ?",
                [*params_like, *params, teto],
            ).fetchall()
            candidatos = [dict(linha) for linha in linhas]
        if documento_norm:
            candidatos = [
                c for c in candidatos
                if documento_norm in normalize_text(c["arquivo"])
            ]
        return _finalizar(candidatos, termos, frases, limite)
    finally:
        conn.close()


def _buscar_textual_direto(base: Path, termos, frases, limite,
                           extensoes_norm, documento_norm,
                           autor_norm=None) -> list[dict]:
    """Busca extraindo os arquivos na hora (sem índice)."""
    arquivos, _ignorados = scan_library(base)
    metadados_indice = load_index_metadata(base)
    candidatos: list[dict] = []
    for caminho in arquivos:
        if extensoes_norm and caminho.suffix.lower() not in extensoes_norm:
            continue
        rel = caminho.relative_to(base).as_posix()
        if documento_norm and documento_norm not in normalize_text(rel):
            continue
        doc = extract_file(caminho, base)
        extra = metadados_indice.get(rel) or metadados_indice.get(caminho.name)
        if extra is not None:
            doc.metadata.preencher_ausentes(extra)
        if autor_norm and autor_norm not in normalize_text(
            doc.metadata.autor or ""
        ):
            continue
        candidatos.extend(
            {
                "arquivo": rel,
                "ordem": chunk.ordem,
                "texto": chunk.texto,
                "texto_norm": chunk.texto_norm,
                "secao": chunk.secao,
                "secao_norm": normalize_text(chunk.secao) if chunk.secao else None,
                "pagina": chunk.pagina,
                "pagina_tipo": chunk.pagina_tipo,
                "localizacao": chunk.localizacao,
                "extensao": doc.extensao,
                "titulo": doc.metadata.titulo,
                "autor": doc.metadata.autor,
                "ano": doc.metadata.ano,
                "editora": doc.metadata.editora,
                "isbn": doc.metadata.isbn,
                "fonte_metadados": doc.metadata.fonte_metadados,
            }
            for chunk in doc.chunks
        )
    return _finalizar(candidatos, termos, frases, limite)


def search_library(termo: str, limite: int = 10, base_dir=None, index_path=None,
                   *, extensoes=None, documento: str | None = None,
                   autor: str | None = None,
                   atualizar_indice: bool = True) -> list[dict]:
    """Busca ``termo`` na biblioteca e devolve resultados ranqueados.

    Cada resultado: ``arquivo, extensao, titulo, autor, ano, editora, isbn,
    fonte_metadados, pagina, pagina_tipo, secao, localizacao, trecho``
    (original, com acentos), ``score`` e ``citacao`` pronta.
    Consulta vazia devolve ``[]``.
    """
    termos, frases = parse_query(termo or "")
    if not termos and not frases:
        return []
    limite = max(1, int(limite))
    base, indice = resolve_paths(base_dir, index_path)
    extensoes_norm = _normalizar_extensoes(extensoes)
    documento_norm = normalize_text(documento) if documento else None
    autor_norm = normalize_text(autor) if autor else None

    if atualizar_indice:
        build_index(base, indice)
    resultados = _buscar_no_indice(
        indice, termos, frases, limite, extensoes_norm, documento_norm,
        autor_norm,
    )
    if resultados is None:
        resultados = _buscar_textual_direto(
            base, termos, frases, limite, extensoes_norm, documento_norm,
            autor_norm,
        )
    return resultados
