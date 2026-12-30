"""Radar de vazamentos: custos mensais pequenos que viram dinheiro grande.

Taxas/frações em decimal (0.28 = 28%); ver ``engines.financial_math``.
"""

from __future__ import annotations

from . import annual_savings, financial_math

__all__ = ["radar_vazamentos"]


def radar_vazamentos(
    itens: list[dict],
    margem_liquida: float | None = None,
) -> dict:
    """Anualiza e ranqueia vazamentos de caixa.

    Cada item é um dict:
        nome (str, obrigatório)
        custo_mensal (obrigatório, >= 0)
        recuperavel_fracao (fração do custo que dá para recuperar,
            padrão 1.0 = tudo)

    O ranking é pelo valor RECUPERÁVEL anual (o que volta pro caixa),
    não pelo custo bruto. Se ``margem_liquida`` (fração) for informada,
    inclui o faturamento equivalente ao total recuperável anual.
    """
    if not itens:
        raise ValueError("informe ao menos um item")

    analisados = []
    for item in itens:
        if "nome" not in item or "custo_mensal" not in item:
            raise ValueError("cada item precisa de 'nome' e 'custo_mensal'")
        custo_mensal = item["custo_mensal"]
        recuperavel = item.get("recuperavel_fracao", 1.0)
        financial_math.validar_numero_finito(
            custo_mensal, f"custo_mensal de {item['nome']!r}"
        )
        financial_math.validar_numero_finito(
            recuperavel, f"recuperavel_fracao de {item['nome']!r}"
        )
        if custo_mensal < 0:
            raise ValueError(f"custo_mensal negativo em {item['nome']!r}")
        if not 0 <= recuperavel <= 1:
            raise ValueError(
                f"recuperavel_fracao de {item['nome']!r} deve ser fração em [0, 1]"
            )
        analisados.append(
            {
                "nome": item["nome"],
                "custo_mensal": custo_mensal,
                "custo_anual": annual_savings.economia_anual(custo_mensal),
                "recuperavel_fracao": recuperavel,
                "recuperavel_mensal": custo_mensal * recuperavel,
                "recuperavel_anual": annual_savings.economia_anual(
                    custo_mensal * recuperavel
                ),
            }
        )

    total_mensal = sum(i["custo_mensal"] for i in analisados)
    total_anual = annual_savings.economia_anual(total_mensal)
    for item in analisados:
        item["participacao_fracao"] = (
            item["custo_anual"] / total_anual if total_anual > 0 else 0.0
        )

    analisados.sort(key=lambda i: i["recuperavel_anual"], reverse=True)
    for posicao, item in enumerate(analisados, start=1):
        item["posicao"] = posicao

    recuperavel_mensal_total = sum(i["recuperavel_mensal"] for i in analisados)
    total_recuperavel_anual = annual_savings.economia_anual(
        recuperavel_mensal_total
    )
    resultado = {
        "itens": analisados,
        "total_custo_mensal": total_mensal,
        "total_custo_anual": total_anual,
        "total_recuperavel_mensal": recuperavel_mensal_total,
        "total_recuperavel_anual": total_recuperavel_anual,
        "premissas": [
            "Custo anual = custo mensal x 12 (sem reajuste).",
            "Ranking pelo recuperável anual, não pelo custo bruto.",
            "recuperavel_fracao é estimativa do chamador (1.0 = recupera tudo).",
        ],
    }
    if margem_liquida is not None:
        resultado["faturamento_equivalente_recuperavel_anual"] = (
            annual_savings.faturamento_equivalente(
                total_recuperavel_anual, margem_liquida
            )
        )
    return resultado
