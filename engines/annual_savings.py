"""Economia anual, custo da inércia e faturamento equivalente.

Taxas em fração decimal (0.28 = 28%); ver ``engines.financial_math``.
"""

from __future__ import annotations

from . import financial_math

__all__ = [
    "custo_da_inercia",
    "economia_acumulada",
    "economia_anual",
    "economia_mensal",
    "faturamento_equivalente",
    "resumo_economia",
]


def economia_mensal(custo_atual_mensal: float, custo_novo_mensal: float) -> float:
    """Economia por mês: custo atual menos custo novo (pode ser negativa)."""
    financial_math.validar_numero_finito(custo_atual_mensal, "custo_atual_mensal")
    financial_math.validar_numero_finito(custo_novo_mensal, "custo_novo_mensal")
    return custo_atual_mensal - custo_novo_mensal


def economia_anual(economia_mensal_valor: float) -> float:
    """Economia de 12 meses a partir da economia mensal (fluxo constante)."""
    financial_math.validar_numero_finito(
        economia_mensal_valor, "economia_mensal_valor"
    )
    return economia_mensal_valor * 12


def economia_acumulada(
    economia_mensal_valor: float,
    anos: int,
    investimento_inicial: float = 0.0,
    crescimento_anual: float = 0.0,
) -> float:
    """Economia acumulada em ``anos`` anos, líquida do investimento inicial.

    ``crescimento_anual`` é fração (0.05 = economia cresce 5% ao ano);
    o primeiro ano não tem crescimento aplicado.
    """
    financial_math.validar_numero_finito(
        economia_mensal_valor, "economia_mensal_valor"
    )
    financial_math.validar_horizonte_anos(anos)
    financial_math.validar_numero_finito(investimento_inicial, "investimento_inicial")
    financial_math.validar_numero_finito(crescimento_anual, "crescimento_anual")
    if crescimento_anual <= -1:
        raise ValueError("crescimento_anual deve ser maior que -1 (fração)")
    anual = economia_anual(economia_mensal_valor)
    if crescimento_anual == 0:
        total = anual * anos
    else:
        total = anual * (((1.0 + crescimento_anual) ** anos - 1.0) / crescimento_anual)
    return total - investimento_inicial


def custo_da_inercia(economia_mensal_valor: float, anos: float = 1.0) -> float:
    """Quanto custa NÃO agir: a economia que se deixa de capturar no período.

    Se a economia mensal é negativa (agir custa mais), o custo da inércia
    também é negativo — ou seja, ficar parado economiza.
    """
    financial_math.validar_horizonte_anos(anos)
    return economia_anual(economia_mensal_valor) * anos


def faturamento_equivalente(economia_anual_valor: float, margem_liquida: float) -> float:
    """Faturamento necessário para gerar o mesmo lucro da economia anual.

    ``economia / margem_liquida``, com margem em fração (0.10 = 10%).
    Economizar R$ 12 mil/ano com margem de 10% equivale a faturar
    R$ 120 mil a mais — sem vender nada a mais.
    """
    financial_math.validar_numero_finito(
        economia_anual_valor, "economia_anual_valor"
    )
    financial_math.validar_numero_finito(margem_liquida, "margem_liquida")
    if not 0 < margem_liquida <= 1:
        raise ValueError("margem_liquida deve ser fração em (0, 1]; ex.: 0.10 = 10%")
    return economia_anual_valor / margem_liquida


def resumo_economia(
    custo_atual_mensal: float,
    custo_novo_mensal: float,
    investimento_inicial: float = 0.0,
    anos: int = 5,
    margem_liquida: float | None = None,
) -> dict:
    """Resumo da economia: mensal, anual, 1º ano, acumulada e inércia."""
    financial_math.validar_numero_finito(investimento_inicial, "investimento_inicial")
    mensal = economia_mensal(custo_atual_mensal, custo_novo_mensal)
    anual = economia_anual(mensal)
    resumo = {
        "economia_mensal": mensal,
        "economia_anual": anual,
        "economia_primeiro_ano_liquida": anual - investimento_inicial,
        "economia_acumulada": economia_acumulada(mensal, anos, investimento_inicial),
        "anos": anos,
        "investimento_inicial": investimento_inicial,
        "custo_inercia_anual": custo_da_inercia(mensal, 1),
        "custo_inercia_acumulado": custo_da_inercia(mensal, anos),
        "premissas": [
            "Economia mensal constante, sem reajuste/inflação no período.",
            "Economia do 1º ano e acumulada são líquidas do investimento inicial.",
            "Custo da inércia é a economia bruta não capturada (sem descontar "
            "investimento, que também não é gasto ao ficar parado).",
        ],
    }
    if margem_liquida is not None:
        resumo["faturamento_equivalente_anual"] = faturamento_equivalente(
            anual, margem_liquida
        )
    return resumo
