"""Projeção de patrimônio com aportes mensais.

Taxas em fração decimal (0.10 = 10% ao ano); ver ``engines.financial_math``.
"""

from __future__ import annotations

from . import financial_math

__all__ = ["aporte_necessario", "patrimonio_final", "projetar_patrimonio"]


def projetar_patrimonio(
    patrimonio_inicial: float,
    aporte_mensal: float,
    taxa_anual: float,
    anos: int,
    crescimento_aporte_anual: float = 0.0,
) -> list[dict]:
    """Projeta o patrimônio ano a ano, com capitalização mensal.

    A taxa anual (fração) é convertida para mensal por equivalência
    composta. O aporte entra no FIM de cada mês (não rende no mês do
    aporte). ``crescimento_aporte_anual`` (fração) reajusta o aporte a
    cada novo ano. Sem impostos, taxas ou inflação — premissa explícita.
    """
    financial_math.validar_horizonte_anos(anos, minimo=1)
    for nome, valor in [
        ("patrimonio_inicial", patrimonio_inicial),
        ("aporte_mensal", aporte_mensal),
        ("taxa_anual", taxa_anual),
        ("crescimento_aporte_anual", crescimento_aporte_anual),
    ]:
        financial_math.validar_numero_finito(valor, nome)
    if taxa_anual <= -1:
        raise ValueError("taxa_anual deve ser maior que -1 (fração)")
    if crescimento_aporte_anual <= -1:
        raise ValueError("crescimento_aporte_anual deve ser maior que -1 (fração)")

    taxa_mensal = financial_math.taxa_mensal_de_anual(taxa_anual)
    patrimonio = patrimonio_inicial
    aportes_acumulados = 0.0
    projecao = []
    for ano in range(1, int(anos) + 1):
        aporte = aporte_mensal * (1.0 + crescimento_aporte_anual) ** (ano - 1)
        for _ in range(12):
            patrimonio = patrimonio * (1.0 + taxa_mensal) + aporte
            aportes_acumulados += aporte
        projecao.append(
            {
                "ano": ano,
                "aporte_mensal": aporte,
                "aportes_acumulados": aportes_acumulados,
                "rendimento_acumulado": patrimonio
                - patrimonio_inicial
                - aportes_acumulados,
                "patrimonio": patrimonio,
            }
        )
    return projecao


def patrimonio_final(
    patrimonio_inicial: float,
    aporte_mensal: float,
    taxa_anual: float,
    anos: int,
    crescimento_aporte_anual: float = 0.0,
) -> float:
    """Patrimônio ao fim do período (último ano de ``projetar_patrimonio``)."""
    return projetar_patrimonio(
        patrimonio_inicial, aporte_mensal, taxa_anual, anos, crescimento_aporte_anual
    )[-1]["patrimonio"]


def aporte_necessario(
    meta: float,
    patrimonio_inicial: float,
    taxa_anual: float,
    anos: int,
) -> float:
    """Aporte mensal constante (fim do mês) para atingir ``meta``.

    Retorna 0 se o patrimônio inicial capitalizado já atinge a meta.
    """
    financial_math.validar_horizonte_anos(anos, minimo=1)
    for nome, valor in [
        ("meta", meta),
        ("patrimonio_inicial", patrimonio_inicial),
        ("taxa_anual", taxa_anual),
    ]:
        financial_math.validar_numero_finito(valor, nome)
    if taxa_anual <= -1:
        raise ValueError("taxa_anual deve ser maior que -1 (fração)")
    meses = int(anos) * 12
    taxa_mensal = financial_math.taxa_mensal_de_anual(taxa_anual)
    inicial_capitalizado = financial_math.valor_futuro(
        patrimonio_inicial, taxa_mensal, meses
    )
    falta = meta - inicial_capitalizado
    if falta <= 0:
        return 0.0
    if taxa_mensal == 0:
        return falta / meses
    return falta * taxa_mensal / ((1.0 + taxa_mensal) ** meses - 1.0)
