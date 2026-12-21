"""Busca "semântica" TF-IDF/cosseno sobre os trechos da biblioteca.

Honestidade do método: isto é **similaridade lexical ponderada**
(TF-IDF + cosseno, só biblioteca padrão), **não** embedding neural.
Não entende sinônimos ("herança" não casa "herdeiros" sem radicalização)
nem sentido além da sobreposição de termos ponderada pela raridade —
mas, diferente de ``search_library`` (AND de todos os termos / frase
exata), aqui nenhum termo é obrigatório: trechos que compartilham os
termos mais discriminativos da consulta sobem no ranking mesmo sem a
frase exata e mesmo faltando algum termo.

Como funciona:

- Tokenização sem acentos/minúsculas (``normalize_text``), tokens
  ``[a-z0-9]+`` com 2+ caracteres, stopwords básicas do português
  removidas da consulta e dos trechos.
- Pré-filtro de performance: quando há índice SQLite, só os chunks cujo
  ``texto_norm`` contém ao menos um termo da consulta (``LIKE`` com OR)
  viram candidatos; sem índice, os arquivos são extraídos na hora
  (``scan_library``/``extract_file``, como o fallback de ``search.py``)
  e o mesmo pré-filtro é aplicado em Python.
- TF sublinear (``1 + ln(tf)``), IDF suavizado estilo scikit-learn
  (``ln((1 + N) / (1 + df)) + 1``) calculado sobre o conjunto de
  candidatos, vetor da consulta com o mesmo IDF e cosseno entre o
  vetor da consulta e o vetor completo de cada chunk candidato
  (norma sobre todos os tokens do chunk, não só os da consulta —
  trecho longo e disperso é penalizado, trecho focado sobe).
- Retorno no mesmo formato de ``search_library`` (trecho ORIGINAL com
  acentos, metadados só do arquivo/índice — nada inventado, citação
  pronta), acrescido de ``score_semantico`` (cosseno TF-IDF com encolhimento por tamanho,
  em ``[0, 1]``,
  espelhado em ``score`` por compatibilidade) e ``metodo``.
- Consulta vazia, só com stopwords ou sem nenhum termo em comum com a
  base devolve ``[]`` — sem exceção. Índice ausente/vazio/sem tabela
  ``chunks`` (ou ilegível) cai para a extração direta; base inexistente
  ou sem arquivos pesquisáveis também devolve ``[]``. Índice presente
  e populado é a fonte da verdade: sem candidatos, o retorno é ``[]``
  (não reextrai por fora do índice).
"""

from __future__ import annotations

import math
import re
import sqlite3
from collections import Counter
from pathlib import Path

from .citations import format_citation
from .extractors import extract_file, scan_library
from .indexer import build_index, connect_index, resolve_paths
from .metadata import load_index_metadata, normalize_text
from .ranking import make_excerpt

METODO = "tf-idf-cosseno (similaridade lexical ponderada, não embedding neural)"

_RE_TOKEN = re.compile(r"[a-z0-9]+")

# Stopwords básicas do português, já na forma normalizada (sem acentos).
# Lista curta e conservadora: só palavras funcionais; nenhum termo de
# domínio (lei, imposto, holding...) é removido.
STOPWORDS_PT = frozenset({
    "a", "o", "e", "de", "da", "do", "das", "dos", "em", "no", "na",
    "nos", "nas", "por", "pelo", "pela", "pelos", "pelas", "para",
    "com", "sem", "que", "se", "como", "mais", "mas", "ao", "aos",
    "um", "uma", "uns", "umas", "ser", "sao", "foi", "era", "esta",
    "este", "isso", "esse", "essa", "estes", "estas", "esses", "essas",
    "aquele", "aquela", "isto", "aquilo", "meu", "minha", "seu", "sua",
    "seus", "suas", "nosso", "nossa", "ele", "ela", "eles", "elas",
    "voce", "voces", "eu", "tu", "ja", "nao", "muito", "muita",
    "pouco", "quando", "onde", "qual", "quais", "quem", "porque",
    "pois", "entao", "assim", "tambem", "sobre", "entre", "ate",
    "apos", "antes", "durante", "contra", "sob", "desde", "ou",
    "nem", "seja", "sejam", "ter", "tem", "tinha", "haver", "ha",
    "lhe", "lhes", "me", "te", "vos", "os", "as", "lo", "la",
})

_CAMPOS = (
    "c.arquivo, c.ordem, c.texto, c.texto_norm, c.secao, c.secao_norm, "
    "c.pagina, c.pagina_tipo, c.localizacao, "
    "d.extensao, d.titulo, d.autor, d.ano, d.editora, d.isbn, "
    "d.fonte_metadados"
)


def tokenizar(texto: str) -> list[str]:
    """Tokens normalizados (sem acentos), sem stopwords, com 2+ chars."""
    return [
        token
        for token in _RE_TOKEN.findall(normalize_text(texto or ""))
        if len(token) >= 2 and token not in STOPWORDS_PT
    ]


def _tf_sublinear(contagem: int) -> float:
    return 1.0 + math.log(contagem) if contagem > 0 else 0.0


def _ranquear(candidatos: list[dict], termos_consulta: list[str],
              limite: int) -> list[dict]:
    """TF-IDF/cosseno real sobre os candidatos (dicts com texto_norm)."""
    if not candidatos or not termos_consulta:
        return []

    contagens: list[Counter] = []
    df: Counter = Counter()
    for candidato in candidatos:
        contagem = Counter(tokenizar(candidato.get("texto_norm") or ""))
        contagens.append(contagem)
        df.update(contagem.keys())  # df = nº de chunks com o token

    n = len(candidatos)
    idf = {
        token: math.log((1 + n) / (1 + frequencia)) + 1.0
        for token, frequencia in df.items()
    }
    # Termo da consulta ausente de todos os candidatos: df=0, idf máximo;
    # ele só infla a norma da consulta (penaliza todo mundo por igual).
    idf_ausente = math.log(1 + n) + 1.0

    consulta_tf = Counter(termos_consulta)
    vetor_consulta = {
        termo: _tf_sublinear(tf) * idf.get(termo, idf_ausente)
        for termo, tf in consulta_tf.items()
    }
    norma_consulta = math.sqrt(sum(v * v for v in vetor_consulta.values()))
    if norma_consulta == 0:
        return []

    pontuados: list[tuple[float, dict]] = []
    for candidato, contagem in zip(candidatos, contagens):
        if not contagem:
            continue
        produto = sum(
            peso * _tf_sublinear(contagem.get(termo, 0)) * idf[termo]
            for termo, peso in vetor_consulta.items()
            if contagem.get(termo)
        )
        if produto <= 0:
            continue
        norma_chunk = math.sqrt(sum(
            (_tf_sublinear(tf) * idf[token]) ** 2
            for token, tf in contagem.items()
        ))
        if norma_chunk == 0:
            continue
        cosseno = produto / (norma_consulta * norma_chunk)
        n_tokens = sum(contagem.values())
        fator_tamanho = n_tokens / (n_tokens + 8)
        score = min(cosseno, 1.0) * fator_tamanho
        pontuados.append((round(score, 6), candidato))

    pontuados.sort(
        key=lambda item: (
            -item[0],
            item[1].get("arquivo") or "",
            item[1].get("ordem") or 0,
        )
    )

    resultados = []
    for score, c in pontuados[:limite]:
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
            "trecho": make_excerpt(
                c.get("texto") or "", list(consulta_tf), []
            ),
            "score": score,
            "score_semantico": score,
            "metodo": METODO,
        }
        resultado["citacao"] = format_citation(resultado)
        resultados.append(resultado)
    return resultados


def _candidatos_do_indice(indice: Path,
                          termos: list[str]) -> list[dict] | None:
    """Chunks candidatos via índice; None se ausente/vazio/ilegível.

    Pré-filtro: ``texto_norm LIKE`` com OR entre os termos (termos são
    ``[a-z0-9]+``, sem curingas de LIKE). Lista vazia significa índice
    populado sem nenhum termo em comum — resposta legítima, sem fallback.
    """
    if not indice.is_file():
        return None
    try:
        conn = connect_index(indice, criar=False)
    except sqlite3.Error:
        return None
    try:
        if not conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name='chunks'"
        ).fetchone():
            return None
        total = conn.execute(
            "SELECT COUNT(*) FROM chunks "
            "WHERE texto_norm IS NOT NULL AND texto_norm != ''"
        ).fetchone()[0]
        if not total:
            return None
        condicoes = " OR ".join("c.texto_norm LIKE ?" for _ in termos)
        linhas = conn.execute(
            f"SELECT {_CAMPOS} FROM chunks c "
            "JOIN documents d ON d.arquivo = c.arquivo "
            f"WHERE {condicoes}",
            [f"%{termo}%" for termo in termos],
        ).fetchall()
        return [dict(linha) for linha in linhas]
    except sqlite3.Error:
        return None
    finally:
        conn.close()


def _candidatos_extracao_direta(base: Path,
                                termos: list[str]) -> list[dict]:
    """Fallback sem índice: extrai os arquivos na hora (como search.py)."""
    arquivos, _ignorados = scan_library(base)
    metadados_indice = load_index_metadata(base)
    conjunto_termos = set(termos)
    candidatos: list[dict] = []
    for caminho in arquivos:
        rel = caminho.relative_to(base).as_posix()
        doc = extract_file(caminho, base)
        extra = metadados_indice.get(rel) or metadados_indice.get(caminho.name)
        if extra is not None:
            doc.metadata.preencher_ausentes(extra)
        for chunk in doc.chunks:
            if not conjunto_termos.intersection(tokenizar(chunk.texto_norm)):
                continue  # mesmo pré-filtro do caminho via índice
            candidatos.append({
                "arquivo": rel,
                "ordem": chunk.ordem,
                "texto": chunk.texto,
                "texto_norm": chunk.texto_norm,
                "secao": chunk.secao,
                "secao_norm": (
                    normalize_text(chunk.secao) if chunk.secao else None
                ),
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
            })
    return candidatos


def pesquisar_semantico(consulta: str, limite: int = 5, base_dir=None,
                        index_path=None,
                        atualizar_indice: bool = True) -> list[dict]:
    """Busca TF-IDF/cosseno de ``consulta`` na biblioteca.

    Mesmo formato de ``search_library`` (``arquivo, extensao, titulo,
    autor, ano, editora, isbn, fonte_metadados, pagina, pagina_tipo,
    secao, localizacao, trecho`` original, ``citacao``), mais
    ``score_semantico``/``score`` (cosseno) e ``metodo``. Aspas na
    consulta não exigem frase exata — viram termos comuns. Consulta
    vazia/só stopwords/sem termo em comum devolve ``[]``.
    """
    termos = tokenizar(consulta or "")
    if not termos:
        return []
    limite = max(1, int(limite))
    base, indice = resolve_paths(base_dir, index_path)

    if atualizar_indice:
        build_index(base, indice)
    candidatos = _candidatos_do_indice(indice, sorted(set(termos)))
    if candidatos is None:
        candidatos = _candidatos_extracao_direta(base, termos)
    return _ranquear(candidatos, termos, limite)
