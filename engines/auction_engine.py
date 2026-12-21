"""Análise simplificada de leilão: deságio, margem, yield e lance máximo.

Taxas/alíquotas em fração decimal (0.15 = 15%); ver
``engines.financial_math``. Nenhum custo é presumido: débitos propter
rem, ITBI, comissão do leiloeiro, desocupação, reforma e registro só
entram se informados em ``custos_adicionais``.

Isto é simulação aritmética a partir das premissas informadas, nunca
garantia de arrematação, de revenda pelo valor de referência ou de
renda. Conferir edital, matrícula e débitos antes de dar lance.
"""

from __future__ import annotations

import math

__all__ = ["analisar_leilao"]


def _validar_numero(valor: float, nome: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{nome} deve ser número; recebido {valor!r}")
    if not math.isfinite(valor):
        raise ValueError(f"{nome} deve ser finito; recebido {valor!r}")


def analisar_leilao(
    valor_avaliacao: float,
    lance: float,
    custos_adicionais: dict[str, float] | float,
    valor_mercado_estimado: float | None = None,
    renda_mensal_esperada: float = 0.0,
    custos_mensais: float = 0.0,
    ganho_capital_aliquota: float = 0.0,
    margem_alvo_fracao: float | None = None,
) -> dict:
    """Analisa um lance de leilão contra avaliação e mercado estimado.

    ``custos_adicionais`` aceita um total (número) ou um dict de itens
    (ex.: ``{"itbi": 10000, "comissao": 15000}``) — só o que for
    informado entra no custo total. O valor de referência da margem é
    ``valor_mercado_estimado`` se informado, senão ``valor_avaliacao``.

    Margem bruta = referência - custo total. Margem líquida simplificada
    desconta ``ganho_capital_aliquota`` sobre o ganho positivo
    (referência - custo total); sem ganho, o imposto simplificado é 0.
    Yield mensal = (renda - custos mensais) / custo total; o anual é o
    mensal x 12 (simples, sem capitalização).

    ``margem_alvo_fracao`` é a margem líquida simplificada desejada
    sobre o valor de referência; o lance máximo resolve
    ``(referência - lance - custos) * (1 - alíquota) = margem * referência``,
    ou seja ``lance = referência - custos - margem * referência /
    (1 - alíquota)``. Sem margem alvo informada, o lance máximo é
    ``None`` (nenhuma margem é presumida). Lance máximo negativo é
    reportado como 0 com ``lance_maximo_inviavel=True``.
    """
    for nome, valor in [
        ("valor_avaliacao", valor_avaliacao),
        ("lance", lance),
        ("renda_mensal_esperada", renda_mensal_esperada),
        ("custos_mensais", custos_mensais),
        ("ganho_capital_aliquota", ganho_capital_aliquota),
    ]:
        _validar_numero(valor, nome)
    if valor_mercado_estimado is not None:
        _validar_numero(valor_mercado_estimado, "valor_mercado_estimado")
        if valor_mercado_estimado <= 0:
            raise ValueError("valor_mercado_estimado deve ser positivo")
    if margem_alvo_fracao is not None:
        _validar_numero(margem_alvo_fracao, "margem_alvo_fracao")
        if not 0 <= margem_alvo_fracao < 1:
            raise ValueError(
                "margem_alvo_fracao deve ser fração em [0, 1); ex.: 0.20 = 20%"
            )
    if valor_avaliacao <= 0:
        raise ValueError("valor_avaliacao deve ser positivo")
    if lance < 0:
        raise ValueError("lance deve ser >= 0")
    if renda_mensal_esperada < 0 or custos_mensais < 0:
        raise ValueError("renda_mensal_esperada e custos_mensais devem ser >= 0")
    if not 0 <= ganho_capital_aliquota <= 1:
        raise ValueError(
            "ganho_capital_aliquota deve ser fração em [0, 1]; ex.: 0.15 = 15%"
        )

    if isinstance(custos_adicionais, dict):
        itens = dict(custos_adicionais)
        for nome_item, valor_item in itens.items():
            _validar_numero(valor_item, f"custos_adicionais[{nome_item!r}]")
            if valor_item < 0:
                raise ValueError(
                    f"custos_adicionais[{nome_item!r}] deve ser >= 0"
                )
        custos_total = float(sum(itens.values()))
    else:
        _validar_numero(custos_adicionais, "custos_adicionais")
        if custos_adicionais < 0:
            raise ValueError("custos_adicionais deve ser >= 0")
        itens = {}
        custos_total = float(custos_adicionais)

    referencia = (
        valor_mercado_estimado
        if valor_mercado_estimado is not None
        else valor_avaliacao
    )
    base_referencia = (
        "valor_mercado_estimado"
        if valor_mercado_estimado is not None
        else "valor_avaliacao"
    )
    custo_total = lance + custos_total

    margem_bruta = referencia - custo_total
    imposto_ganho = ganho_capital_aliquota * max(margem_bruta, 0.0)
    margem_liquida = margem_bruta - imposto_ganho

    renda_liquida_mensal = renda_mensal_esperada - custos_mensais
    if custo_total > 0:
        yield_bruto_mensal: float | None = renda_mensal_esperada / custo_total
        yield_liquido_mensal: float | None = renda_liquida_mensal / custo_total
    else:
        yield_bruto_mensal = None
        yield_liquido_mensal = None

    lance_maximo: float | None = None
    lance_maximo_inviavel = False
    lance_maximo_motivo: str | None = None
    if margem_alvo_fracao is None:
        lance_maximo_motivo = "margem_alvo_fracao não informada; nenhuma margem presumida."
    elif ganho_capital_aliquota >= 1:
        lance_maximo_motivo = (
            "ganho_capital_aliquota = 1 (100%): margem líquida positiva "
            "é impossível neste modelo simplificado."
        )
    else:
        bruto = (
            referencia
            - custos_total
            - margem_alvo_fracao * referencia / (1.0 - ganho_capital_aliquota)
        )
        if bruto < 0:
            lance_maximo = 0.0
            lance_maximo_inviavel = True
            lance_maximo_motivo = (
                "Custos adicionais já consomem a margem alvo: nem lance "
                "zero atinge a margem desejada."
            )
        else:
            lance_maximo = bruto

    return {
        "valor_avaliacao": valor_avaliacao,
        "valor_mercado_estimado": valor_mercado_estimado,
        "valor_referencia_margem": referencia,
        "base_referencia_margem": base_referencia,
        "lance": lance,
        "custos_adicionais_itens": itens,
        "custos_adicionais_total": custos_total,
        "custo_total": custo_total,
        "desagio_sobre_avaliacao": 1.0 - lance / valor_avaliacao,
        "desagio_sobre_mercado": (
            1.0 - lance / valor_mercado_estimado
            if valor_mercado_estimado is not None
            else None
        ),
        "desagio_custo_total_sobre_referencia": 1.0 - custo_total / referencia,
        "margem_potencial_bruta": margem_bruta,
        "margem_bruta_fracao_sobre_referencia": margem_bruta / referencia,
        "retorno_bruto_fracao_sobre_custo_total": (
            margem_bruta / custo_total if custo_total > 0 else None
        ),
        "imposto_ganho_capital_simplificado": imposto_ganho,
        "margem_potencial_liquida": margem_liquida,
        "margem_liquida_fracao_sobre_referencia": margem_liquida / referencia,
        "renda_liquida_mensal": renda_liquida_mensal,
        "yield_bruto_mensal": yield_bruto_mensal,
        "yield_liquido_mensal": yield_liquido_mensal,
        "yield_liquido_anual_simples": (
            yield_liquido_mensal * 12 if yield_liquido_mensal is not None else None
        ),
        "margem_alvo_fracao": margem_alvo_fracao,
        "lance_maximo_para_margem_alvo": lance_maximo,
        "lance_maximo_inviavel": lance_maximo_inviavel,
        "lance_maximo_motivo": lance_maximo_motivo,
        "premissas": [
            "Custos adicionais só entram se informados: débitos propter "
            "rem (ex.: condomínio/IPTU), ITBI, comissão do leiloeiro, "
            "desocupação, reforma e registro NÃO são presumidos nem "
            "estimados pela engine.",
            "Margem calculada sobre o valor de referência (mercado "
            "estimado, se informado; senão a avaliação) como se a "
            "revenda ocorresse por esse valor — projeção, nunca garantia "
            "de preço, prazo ou liquidez.",
            "Imposto de ganho de capital simplificado: alíquota "
            "informada (fração: 0.15 = 15%) sobre o ganho positivo "
            "(referência - custo total); sem isenções, reduções ou "
            "custos de venda além dos informados.",
            "Yield = renda líquida mensal / custo total; anual é o "
            "mensal x 12 (simples). Vacância, inadimplência e reajuste "
            "de renda não são modelados.",
            "Lance máximo resolve a margem líquida simplificada alvo "
            "sobre a referência, já descontando custos adicionais e o "
            "imposto simplificado.",
        ],
    }
