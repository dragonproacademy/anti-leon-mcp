"""Projeção simples de fluxo de caixa mensal."""

from __future__ import annotations

from collections.abc import Sequence

from . import financial_math

__all__ = ["necessidade_de_caixa", "projetar_fluxo_caixa", "resumo_fluxo_caixa"]


def _expandir(valor: float | Sequence[float], meses: int, nome: str) -> list[float]:
    if isinstance(valor, (int, float)):
        financial_math.validar_numero_finito(valor, nome)
        return [float(valor)] * meses
    sequencia = [float(v) for v in valor]
    for v in sequencia:
        financial_math.validar_numero_finito(v, nome)
    if len(sequencia) != meses:
        raise ValueError(
            f"{nome}: sequência com {len(sequencia)} itens para {meses} meses"
        )
    return sequencia


def projetar_fluxo_caixa(
    saldo_inicial: float,
    entradas_mensais: float | Sequence[float],
    saidas_mensais: float | Sequence[float],
    meses: int = 12,
) -> list[dict]:
    """Projeta o caixa mês a mês.

    Entradas/saídas podem ser um valor constante ou uma sequência com um
    valor por mês. Cada item: mês (1..N), entrada, saída, fluxo líquido e
    saldo acumulado ao fim do mês.
    """
    financial_math.validar_horizonte_meses(meses, "meses")
    financial_math.validar_numero_finito(saldo_inicial, "saldo_inicial")
    entradas = _expandir(entradas_mensais, meses, "entradas_mensais")
    saidas = _expandir(saidas_mensais, meses, "saidas_mensais")

    projecao = []
    saldo = saldo_inicial
    for mes, (entrada, saida) in enumerate(zip(entradas, saidas, strict=True), start=1):
        fluxo = entrada - saida
        saldo += fluxo
        projecao.append(
            {
                "mes": mes,
                "entrada": entrada,
                "saida": saida,
                "fluxo_liquido": fluxo,
                "saldo_acumulado": saldo,
            }
        )
    return projecao


def resumo_fluxo_caixa(projecao: list[dict]) -> dict:
    """Resume uma projeção: saldo final, menor saldo e meses no negativo."""
    if not projecao:
        raise ValueError("projecao vazia")
    menor = min(projecao, key=lambda item: item["saldo_acumulado"])
    return {
        "saldo_final": projecao[-1]["saldo_acumulado"],
        "menor_saldo": menor["saldo_acumulado"],
        "mes_menor_saldo": menor["mes"],
        "meses_negativos": sum(1 for i in projecao if i["saldo_acumulado"] < 0),
        "fluxo_total": sum(i["fluxo_liquido"] for i in projecao),
    }


def necessidade_de_caixa(projecao: list[dict]) -> float:
    """Colchão mínimo para o saldo projetado nunca ficar negativo."""
    return max(0.0, -resumo_fluxo_caixa(projecao)["menor_saldo"])
