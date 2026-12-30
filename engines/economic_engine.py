"""Motor econômico: orquestra um cenário e monta o placar do caixa.

Reusa ``financial_math`` (VPL/TIR/payback/ROI) e ``annual_savings``;
não reimplementa fórmula alguma. Taxas em fração (0.28 = 28%).
"""

from __future__ import annotations

from . import annual_savings, financial_math

__all__ = ["analisar_cenario", "placar_do_caixa"]


def analisar_cenario(
    investimento_inicial: float,
    economia_mensal: float,
    custos_recorrentes_mensais: float = 0.0,
    horizonte_meses: int = 60,
    taxa_desconto_anual: float = 0.0,
) -> dict:
    """Analisa um cenário de economia com investimento e custos recorrentes.

    ``economia_mensal`` é a economia bruta mensal; o fluxo líquido mensal é
    ``economia_mensal - custos_recorrentes_mensais``. Retorna o placar do
    caixa (dict) mais a série de fluxos mensais (t=0 é o investimento).
    """
    for nome, valor in [
        ("investimento_inicial", investimento_inicial),
        ("economia_mensal", economia_mensal),
        ("custos_recorrentes_mensais", custos_recorrentes_mensais),
        ("taxa_desconto_anual", taxa_desconto_anual),
    ]:
        financial_math.validar_numero_finito(valor, nome)
    if investimento_inicial < 0:
        raise ValueError("investimento_inicial deve ser >= 0")
    if custos_recorrentes_mensais < 0:
        raise ValueError("custos_recorrentes_mensais deve ser >= 0")
    financial_math.validar_horizonte_meses(horizonte_meses)
    if taxa_desconto_anual <= -1:
        raise ValueError("taxa_desconto_anual deve ser maior que -1 (fração)")

    fluxo_mensal = economia_mensal - custos_recorrentes_mensais
    taxa_mensal = financial_math.taxa_mensal_de_anual(taxa_desconto_anual)
    fluxos = [-investimento_inicial] + [fluxo_mensal] * horizonte_meses

    acumulado_horizonte = fluxo_mensal * horizonte_meses - investimento_inicial
    tir_mensal = financial_math.tir(fluxos)
    placar = {
        "investimento_inicial": investimento_inicial,
        "economia_mensal_bruta": economia_mensal,
        "custos_recorrentes_mensais": custos_recorrentes_mensais,
        "fluxo_mensal_liquido": fluxo_mensal,
        "economia_anual_liquida": annual_savings.economia_anual(fluxo_mensal),
        "primeiro_ano_liquido": annual_savings.economia_anual(fluxo_mensal)
        - investimento_inicial,
        "acumulado_horizonte": acumulado_horizonte,
        "horizonte_meses": horizonte_meses,
        "payback_meses": financial_math.payback_simples(
            investimento_inicial, fluxo_mensal
        ),
        "payback_descontado_meses": financial_math.payback_descontado(
            investimento_inicial, fluxo_mensal, taxa_mensal
        ),
        "roi_12_meses": (
            financial_math.roi(
                annual_savings.economia_anual(fluxo_mensal) - investimento_inicial,
                investimento_inicial,
            )
            if investimento_inicial > 0
            else None
        ),
        "roi_horizonte": (
            financial_math.roi(acumulado_horizonte, investimento_inicial)
            if investimento_inicial > 0
            else None
        ),
        "vpl": financial_math.vpl(taxa_mensal, fluxos),
        "taxa_desconto_anual": taxa_desconto_anual,
        "tir_mensal": tir_mensal,
        "tir_anualizada": (
            financial_math.taxa_anual_de_mensal(tir_mensal)
            if tir_mensal is not None
            else None
        ),
        "premissas": [
            "Fluxo mensal líquido constante no horizonte, sem reajuste.",
            "Taxa de desconto anual (fração) convertida para mensal por "
            "equivalência composta: (1 + t) ** (1/12) - 1.",
            "ROI é fração (0.30 = 30%) sobre o investimento inicial, com "
            "ganho já líquido do investimento; None se investimento é zero.",
            "Payback/TIR são None quando o fluxo líquido não recupera o "
            "investimento — não significam zero.",
            "Impostos só entram se já estiverem embutidos na economia ou "
            "nos custos recorrentes informados.",
        ],
    }
    return {"placar_do_caixa": placar, "fluxos_mensais": fluxos}


def placar_do_caixa(
    investimento_inicial: float,
    economia_mensal: float,
    custos_recorrentes_mensais: float = 0.0,
    horizonte_meses: int = 60,
    taxa_desconto_anual: float = 0.0,
) -> dict:
    """Atalho: retorna só o dict do placar do caixa de ``analisar_cenario``."""
    return analisar_cenario(
        investimento_inicial,
        economia_mensal,
        custos_recorrentes_mensais,
        horizonte_meses,
        taxa_desconto_anual,
    )["placar_do_caixa"]
