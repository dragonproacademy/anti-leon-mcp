"""Valuation simplificado: múltiplos e DCF, com premissas explícitas.

Taxas em fração decimal (0.10 = 10%); ver ``engines.financial_math``.
Múltiplos, crescimento e taxa de desconto são SEMPRE informados pelo
chamador — esta engine não presume múltiplo de setor nem taxa alguma.

Isto é projeção aritmética a partir das premissas informadas, nunca
garantia de valor de mercado nem recomendação de compra/venda.
"""

from __future__ import annotations

import math
import statistics

__all__ = ["valuation_empresa"]


def _validar_numero(valor: float, nome: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{nome} deve ser número; recebido {valor!r}")
    if not math.isfinite(valor):
        raise ValueError(f"{nome} deve ser finito; recebido {valor!r}")


def valuation_empresa(
    receita_anual: float,
    ebitda_anual: float,
    multiplo_receita: float,
    multiplo_ebitda: float,
    fluxo_caixa_livre_anual: float,
    crescimento_anual: float,
    taxa_desconto_anual: float,
    anos_projecao: int = 5,
    divida_liquida: float = 0.0,
    caixa: float = 0.0,
) -> dict:
    """Estima o enterprise value (EV) por múltiplos e DCF simplificado.

    Métodos:
        EV por receita = ``receita_anual * multiplo_receita``
        EV por EBITDA  = ``ebitda_anual * multiplo_ebitda``
        DCF: ``fluxo_caixa_livre_anual`` é o fluxo do ano-base (ano 0);
            o fluxo projetado do ano ``t`` (1..anos_projecao) é
            ``FCL * (1 + crescimento) ** t``, descontado a
            ``taxa_desconto_anual``. O valor terminal de Gordon,
            ``FCL * (1 + crescimento) ** (anos + 1) / (desconto -
            crescimento)``, só é calculado se ``desconto > crescimento``;
            caso contrário o DCF inteiro é ``None`` (com o motivo em
            ``metodos_invalidos``), pois sem valor terminal válido o
            método ficaria incompleto e não comparável.

    EBITDA <= 0 torna o múltiplo de EBITDA inválido (``None`` explicado),
    sem invalidar os demais métodos. A faixa (mín/média/mediana/máx) é
    calculada só sobre os métodos válidos. Equity value de cada método
    e da faixa = ``EV - divida_liquida + caixa`` — atenção: se
    ``divida_liquida`` já estiver líquida do caixa, informe ``caixa=0``
    para não contar o caixa duas vezes.
    """
    for nome, valor in [
        ("receita_anual", receita_anual),
        ("ebitda_anual", ebitda_anual),
        ("multiplo_receita", multiplo_receita),
        ("multiplo_ebitda", multiplo_ebitda),
        ("fluxo_caixa_livre_anual", fluxo_caixa_livre_anual),
        ("crescimento_anual", crescimento_anual),
        ("taxa_desconto_anual", taxa_desconto_anual),
        ("divida_liquida", divida_liquida),
        ("caixa", caixa),
    ]:
        _validar_numero(valor, nome)
    if receita_anual < 0:
        raise ValueError("receita_anual deve ser >= 0")
    if multiplo_receita <= 0 or multiplo_ebitda <= 0:
        raise ValueError("multiplo_receita e multiplo_ebitda devem ser positivos")
    if crescimento_anual <= -1:
        raise ValueError("crescimento_anual deve ser maior que -1 (fração: 0.05 = 5%)")
    if taxa_desconto_anual <= -1:
        raise ValueError("taxa_desconto_anual deve ser maior que -1 (fração: 0.12 = 12%)")
    if isinstance(anos_projecao, bool) or not isinstance(anos_projecao, int):
        raise ValueError("anos_projecao deve ser inteiro positivo")
    if anos_projecao <= 0:
        raise ValueError("anos_projecao deve ser positivo")
    if divida_liquida < 0 or caixa < 0:
        raise ValueError("divida_liquida e caixa devem ser >= 0")

    metodos_invalidos: dict[str, str] = {}
    alertas: list[str] = []

    ev_receita = receita_anual * multiplo_receita

    if ebitda_anual > 0:
        ev_ebitda: float | None = ebitda_anual * multiplo_ebitda
    else:
        ev_ebitda = None
        metodos_invalidos["multiplo_ebitda"] = (
            "EBITDA <= 0: múltiplo de EBITDA não é aplicável."
        )

    fluxos_projetados = [
        fluxo_caixa_livre_anual * (1.0 + crescimento_anual) ** t
        for t in range(1, anos_projecao + 1)
    ]
    vp_fluxos = sum(
        fluxo / (1.0 + taxa_desconto_anual) ** t
        for t, fluxo in enumerate(fluxos_projetados, start=1)
    )
    if taxa_desconto_anual > crescimento_anual:
        valor_terminal = (
            fluxo_caixa_livre_anual
            * (1.0 + crescimento_anual) ** (anos_projecao + 1)
            / (taxa_desconto_anual - crescimento_anual)
        )
        vp_valor_terminal_float = valor_terminal / (
            1.0 + taxa_desconto_anual
        ) ** anos_projecao
        vp_valor_terminal: float | None = vp_valor_terminal_float
        ev_dcf: float | None = vp_fluxos + vp_valor_terminal_float
    else:
        valor_terminal = None
        vp_valor_terminal = None
        ev_dcf = None
        metodos_invalidos["dcf"] = (
            "taxa_desconto_anual <= crescimento_anual: o valor terminal "
            "de Gordon exige desconto > crescimento; DCF não calculado "
            "(não é zero)."
        )
    if fluxo_caixa_livre_anual <= 0:
        alertas.append(
            "Fluxo de caixa livre <= 0: o DCF reflete essa premissa e "
            "tende a subestimar/negativar o EV; revise a base."
        )

    evs = {
        "multiplo_receita": ev_receita,
        "multiplo_ebitda": ev_ebitda,
        "dcf": ev_dcf,
    }
    validos = {nome: ev for nome, ev in evs.items() if ev is not None}
    valores = list(validos.values())

    def _faixa(valores_faixa: list[float]) -> dict:
        return {
            "minimo": min(valores_faixa),
            "media": statistics.fmean(valores_faixa),
            "mediana": statistics.median(valores_faixa),
            "maximo": max(valores_faixa),
        }

    ajuste_equity = -divida_liquida + caixa
    return {
        "enterprise_value_por_metodo": evs,
        "equity_value_por_metodo": {
            nome: (ev + ajuste_equity if ev is not None else None)
            for nome, ev in evs.items()
        },
        "faixa_enterprise_value": _faixa(valores),
        "faixa_equity_value": _faixa([v + ajuste_equity for v in valores]),
        "metodos_validos": sorted(validos),
        "metodos_invalidos": metodos_invalidos,
        "dcf_detalhe": {
            "fluxos_projetados": fluxos_projetados,
            "valor_presente_fluxos": vp_fluxos,
            "valor_terminal": valor_terminal,
            "valor_presente_valor_terminal": vp_valor_terminal,
        },
        "divida_liquida": divida_liquida,
        "caixa": caixa,
        "alertas": alertas,
        "premissas": [
            "Múltiplos, crescimento e desconto informados pelo chamador "
            "(taxas em fração: 0.10 = 10%); nenhum múltiplo de setor é "
            "presumido pela engine.",
            "DCF simplificado: fluxo do ano t = FCL base x (1 + "
            "crescimento) ** t, crescimento constante em todo o "
            "horizonte e na perpetuidade (Gordon), sem capex/giro "
            "separados — já devem estar dentro do FCL informado.",
            "Valor terminal de Gordon só com desconto > crescimento; "
            "sem isso o DCF é None explicado, nunca zero.",
            "Faixa (mín/média/mediana/máx) apenas sobre os métodos "
            "válidos; média/mediana não são 'o valor certo'.",
            "Equity value = EV - divida_liquida + caixa; se a dívida já "
            "estiver líquida do caixa, caixa deve ser 0 para não "
            "duplicar.",
            "Projeção a partir das premissas informadas, nunca garantia "
            "de valor de mercado ou de preço de transação.",
        ],
    }
