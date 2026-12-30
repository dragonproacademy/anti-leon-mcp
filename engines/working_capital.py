"""Capital de giro, ciclo financeiro e colchão do split payment.

Taxas em fração decimal (0.28 = 28%); ver ``engines.financial_math``.
"""

from __future__ import annotations

from . import financial_math

__all__ = [
    "analisar_capital_de_giro",
    "capital_de_giro_por_ciclo",
    "capital_de_giro_reserva",
    "ciclo_financeiro_dias",
    "colchao_split_payment",
]

_DIAS_MES = 30.0


def ciclo_financeiro_dias(
    prazo_recebimento_dias: float,
    prazo_estoque_dias: float = 0.0,
    prazo_pagamento_dias: float = 0.0,
) -> float:
    """Ciclo financeiro = recebimento + estoque - pagamento (em dias).

    Positivo: a empresa financia a operação. Negativo: fornecedores e
    clientes financiam a empresa.
    """
    for nome, valor in [
        ("prazo_recebimento_dias", prazo_recebimento_dias),
        ("prazo_estoque_dias", prazo_estoque_dias),
        ("prazo_pagamento_dias", prazo_pagamento_dias),
    ]:
        financial_math.validar_numero_finito(valor, nome)
    return prazo_recebimento_dias + prazo_estoque_dias - prazo_pagamento_dias


def capital_de_giro_por_ciclo(custo_operacional_mensal: float, ciclo_dias: float) -> float:
    """Capital preso no ciclo: custo diário (mês de 30 dias) x dias do ciclo.

    Ciclo negativo não exige capital de giro por esta via: retorna 0.
    """
    financial_math.validar_numero_finito(
        custo_operacional_mensal, "custo_operacional_mensal"
    )
    financial_math.validar_numero_finito(ciclo_dias, "ciclo_dias")
    if custo_operacional_mensal < 0:
        raise ValueError("custo_operacional_mensal deve ser >= 0")
    if ciclo_dias <= 0:
        return 0.0
    return custo_operacional_mensal / _DIAS_MES * ciclo_dias


def capital_de_giro_reserva(custo_fixo_mensal: float, meses_reserva: float) -> float:
    """Reserva de meses de custo fixo (regra prática, alternativa ao ciclo)."""
    financial_math.validar_numero_finito(custo_fixo_mensal, "custo_fixo_mensal")
    financial_math.validar_numero_finito(meses_reserva, "meses_reserva")
    if meses_reserva > financial_math.MAX_HORIZONTE_MESES:
        raise ValueError(
            f"meses_reserva deve ser <= {financial_math.MAX_HORIZONTE_MESES}"
        )
    if custo_fixo_mensal < 0 or meses_reserva < 0:
        raise ValueError("custo_fixo_mensal e meses_reserva devem ser >= 0")
    return custo_fixo_mensal * meses_reserva


def colchao_split_payment(
    faturamento_mensal: float,
    aliquota: float,
    meses_transicao: float = 1.0,
) -> float:
    """Colchão de caixa para a transição ao split payment.

    Com o split payment, o imposto (``faturamento_mensal * aliquota``, com
    alíquota em fração) é retido na liquidação e deixa de transitar pelo
    caixa da empresa até o recolhimento. O colchão cobre esse float que
    some durante ``meses_transicao`` meses.

    IMPORTANTE: isto é necessidade de CAIXA, não custo tributário extra.
    O imposto retido no split é o mesmo imposto devido — somar o colchão
    como despesa seria dupla contagem.
    """
    financial_math.validar_numero_finito(faturamento_mensal, "faturamento_mensal")
    financial_math.validar_numero_finito(aliquota, "aliquota")
    financial_math.validar_numero_finito(meses_transicao, "meses_transicao")
    if meses_transicao > financial_math.MAX_HORIZONTE_MESES:
        raise ValueError(
            f"meses_transicao deve ser <= {financial_math.MAX_HORIZONTE_MESES}"
        )
    if faturamento_mensal < 0:
        raise ValueError("faturamento_mensal deve ser >= 0")
    if not 0 <= aliquota <= 1:
        raise ValueError("aliquota deve ser fração em [0, 1]; ex.: 0.28 = 28%")
    if meses_transicao < 0:
        raise ValueError("meses_transicao deve ser >= 0")
    return faturamento_mensal * aliquota * meses_transicao


def analisar_capital_de_giro(
    custo_operacional_mensal: float,
    prazo_recebimento_dias: float,
    prazo_estoque_dias: float = 0.0,
    prazo_pagamento_dias: float = 0.0,
    custo_fixo_mensal: float | None = None,
    meses_reserva: float = 3.0,
    faturamento_mensal: float = 0.0,
    aliquota_split: float = 0.0,
    meses_transicao_split: float = 1.0,
) -> dict:
    """Consolida ciclo, reserva e colchão do split payment.

    Recomendação: ``max(capital do ciclo + colchão split, reserva)`` — a
    reserva de meses de custo fixo é um piso alternativo, não uma parcela
    somada ao ciclo (somar os dois contaria a mesma proteção duas vezes).
    """
    ciclo = ciclo_financeiro_dias(
        prazo_recebimento_dias, prazo_estoque_dias, prazo_pagamento_dias
    )
    capital_ciclo = capital_de_giro_por_ciclo(custo_operacional_mensal, ciclo)
    reserva = capital_de_giro_reserva(
        custo_operacional_mensal if custo_fixo_mensal is None else custo_fixo_mensal,
        meses_reserva,
    )
    colchao = colchao_split_payment(
        faturamento_mensal, aliquota_split, meses_transicao_split
    )
    return {
        "ciclo_financeiro_dias": ciclo,
        "capital_de_giro_ciclo": capital_ciclo,
        "reserva_custo_fixo": reserva,
        "meses_reserva": meses_reserva,
        "colchao_split_payment": colchao,
        "capital_recomendado": max(capital_ciclo + colchao, reserva),
        "premissas": [
            "Mês de 30 dias para converter custo mensal em custo diário.",
            "Colchão do split payment é caixa que deixa de transitar, não "
            "imposto adicional (sem dupla contagem).",
            "Reserva de custo fixo é piso alternativo ao capital do ciclo, "
            "não parcela somada a ele.",
        ],
    }
