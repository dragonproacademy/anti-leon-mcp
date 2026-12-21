"""Ranking de relevância e recorte de trechos.

Pontuação transparente (sem caixa-preta): frequência dos termos no trecho,
bônus forte para frase exata, bônus para termo/frase no título da seção e
bônus de proximidade quando vários termos aparecem perto um do outro.
Trechos devolvidos são sempre do texto ORIGINAL (com acentos).
"""

from __future__ import annotations

import math
import re

from .metadata import normalize_text, normalize_with_map

_RE_TOKEN = re.compile(r"[a-z0-9]+")
_RE_FRASE = re.compile(r'"([^"]+)"')


def parse_query(consulta: str) -> tuple[list[str], list[str]]:
    """Separa a consulta em (termos, frases), já normalizados sem acentos.

    Frases entre aspas duplas são exatas; o restante vira termos soltos
    (todos obrigatórios — AND). Tokens repetidos são deduplicados.
    """
    frases = [normalize_text(f).strip() for f in _RE_FRASE.findall(consulta or "")]
    frases = [f for f in frases if f]
    resto = _RE_FRASE.sub(" ", consulta or "")
    termos: list[str] = []
    for token in _RE_TOKEN.findall(normalize_text(resto)):
        if token not in termos:
            termos.append(token)
    return termos, frases


def score_chunk(texto_norm: str, secao_norm: str | None,
                termos: list[str], frases: list[str]) -> float:
    """Pontua um trecho normalizado para os termos/frases da consulta."""
    if not texto_norm:
        return 0.0
    pontos = 0.0
    posicoes: list[int] = []
    for frase in frases:
        ocorrencias = texto_norm.count(frase)
        if ocorrencias:
            pontos += 10.0 + 2.0 * math.log1p(ocorrencias)
            posicoes.append(texto_norm.find(frase))
        if secao_norm and frase in secao_norm:
            pontos += 6.0
    for termo in termos:
        ocorrencias = len(re.findall(rf"\b{re.escape(termo)}\b", texto_norm))
        if ocorrencias == 0:
            ocorrencias = texto_norm.count(termo)  # prefixo/substring
            pontos += 0.5 * math.log1p(ocorrencias)
        else:
            pontos += 1.0 + math.log1p(ocorrencias)
        pos = texto_norm.find(termo)
        if pos >= 0:
            posicoes.append(pos)
        if secao_norm and re.search(rf"\b{re.escape(termo)}\b", secao_norm):
            pontos += 3.0
    if len(posicoes) >= 2:
        janela = max(posicoes) - min(posicoes)
        pontos += max(0.0, 3.0 - janela / 200.0)  # termos próximos valem mais
    # Trechos muito longos diluem a relevância.
    pontos /= 1.0 + math.log1p(len(texto_norm)) / 12.0
    return round(pontos, 4)


def make_excerpt(texto_original: str, termos: list[str], frases: list[str],
                 *, largura: int = 320) -> str:
    """Recorta trecho do texto original ao redor da primeira ocorrência."""
    if len(texto_original) <= largura:
        return texto_original.strip()
    norm, mapa = normalize_with_map(texto_original)
    posicoes = []
    for alvo in frases + termos:
        pos = norm.find(alvo)
        if pos >= 0:
            posicoes.append(pos)
    if not posicoes:
        return texto_original[:largura].strip() + " […]"
    centro = mapa[min(posicoes)]
    inicio = max(0, centro - largura // 3)
    fim = min(len(texto_original), inicio + largura)
    inicio = max(0, fim - largura)
    trecho = texto_original[inicio:fim].strip()
    if inicio > 0:
        trecho = "[…] " + trecho
    if fim < len(texto_original):
        trecho += " […]"
    return trecho


def rank_results(resultados: list[dict], termos: list[str],
                 frases: list[str]) -> list[dict]:
    """Ordena resultados (dicts com texto_norm/secao_norm) por relevância."""
    for r in resultados:
        r["score"] = score_chunk(
            r.get("texto_norm") or "", r.get("secao_norm"), termos, frases
        )
    return sorted(
        resultados,
        key=lambda r: (-r["score"], r.get("arquivo") or "", r.get("ordem") or 0),
    )
