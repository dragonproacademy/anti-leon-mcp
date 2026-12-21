"""Análise simplificada de consórcio: custo total, CET e lance.

Taxas em fração decimal (0.20 = 20%); ver ``engines.financial_math``.
``taxa_administracao_total_fracao`` e ``fundo_reserva_fracao`` são
frações TOTAIS sobre a carta ao longo de todo o prazo (não mensais),
sempre informadas pelo chamador — nenhuma taxa de administradora é
presumida.

Contemplação é incerta (sorteio/lance não garantem data): qualquer CET
aqui é condicional ao mês de contemplação assumido, nunca garantia.
Reajuste da carta/parcelas (INCC/IPCA etc.) não é modelado.
"""

from __future__ import annotations

import math

from . import financial_math

__all__ = ["analisar_consorcio"]


def _validar_numero(valor: float, nome: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{nome} deve ser número; recebido {valor!r}")
    if not math.isfinite(valor):
        raise ValueError(f"{nome} deve ser finito; recebido {valor!r}")


def analisar_consorcio(
    valor_carta: float,
    taxa_administracao_total_fracao: float,
    fundo_reserva_fracao: float,
    prazo_meses: int,
    lance: float = 0.0,
    taxa_oportunidade_anual: float = 0.0,
    meses_ate_contemplacao: int | None = None,
) -> dict:
    """Custo total, CET simplificado e custo de oportunidade do lance.

    Modelo (explícito, simplificado):
        total a pagar = ``carta * (1 + adm + fundo)``, em parcelas
        mensais iguais de ``total / prazo`` (meses 1..prazo).
        O lance é pago no mês da contemplação e AMORTIZA o saldo: as
        parcelas dos meses seguintes são recalculadas sobre o saldo
        restante (o prazo não encurta neste modelo). O total nominal
        pago não muda com o lance — o que muda é o custo de
        oportunidade de imobilizar esse valor.

    CET simplificado: ``custo_sobre_carta_fracao = adm + fundo`` e a
    taxa mensal equivalente é a TIR do fluxo do consorciado (recebe a
    carta no mês da contemplação; paga parcelas e lance). Sem
    ``meses_ate_contemplacao``, assume-se contemplação imediata (mês 0)
    só como cenário de cálculo — contemplação real é incerta.

    Custo de oportunidade do lance: quanto o lance renderia à
    ``taxa_oportunidade_anual`` (fração) da contemplação até o fim do
    prazo: ``lance * ((1 + taxa) ** ((prazo - contemplação) / 12) - 1)``.
    """
    for nome, valor in [
        ("valor_carta", valor_carta),
        ("taxa_administracao_total_fracao", taxa_administracao_total_fracao),
        ("fundo_reserva_fracao", fundo_reserva_fracao),
        ("lance", lance),
        ("taxa_oportunidade_anual", taxa_oportunidade_anual),
    ]:
        _validar_numero(valor, nome)
    if valor_carta <= 0:
        raise ValueError("valor_carta deve ser positivo")
    if taxa_administracao_total_fracao < 0 or fundo_reserva_fracao < 0:
        raise ValueError(
            "taxa_administracao_total_fracao e fundo_reserva_fracao devem "
            "ser >= 0 (frações totais sobre a carta: 0.20 = 20% no prazo todo)"
        )
    if isinstance(prazo_meses, bool) or not isinstance(prazo_meses, int):
        raise ValueError("prazo_meses deve ser inteiro positivo")
    if prazo_meses <= 0:
        raise ValueError("prazo_meses deve ser positivo")
    if lance < 0:
        raise ValueError("lance deve ser >= 0")
    if taxa_oportunidade_anual < 0:
        raise ValueError(
            "taxa_oportunidade_anual deve ser >= 0 (fração: 0.10 = 10% a.a.)"
        )
    if meses_ate_contemplacao is not None:
        if isinstance(meses_ate_contemplacao, bool) or not isinstance(
            meses_ate_contemplacao, int
        ):
            raise ValueError("meses_ate_contemplacao deve ser inteiro >= 0 ou None")
        if not 0 <= meses_ate_contemplacao <= prazo_meses:
            raise ValueError("meses_ate_contemplacao deve estar entre 0 e prazo_meses")

    contemplacao_assumida = (
        meses_ate_contemplacao if meses_ate_contemplacao is not None else 0
    )
    custo_financeiro_total = valor_carta * (
        taxa_administracao_total_fracao + fundo_reserva_fracao
    )
    total_a_pagar = valor_carta + custo_financeiro_total
    parcela_base = total_a_pagar / prazo_meses

    saldo_na_contemplacao = total_a_pagar - parcela_base * contemplacao_assumida
    if lance > saldo_na_contemplacao:
        raise ValueError(
            "lance maior que o saldo devedor no mês da contemplação "
            f"assumida ({saldo_na_contemplacao:.2f}); reduza o lance ou "
            "informe meses_ate_contemplacao menor"
        )
    meses_restantes = prazo_meses - contemplacao_assumida
    saldo_apos_lance = saldo_na_contemplacao - lance
    parcela_apos_lance = (
        saldo_apos_lance / meses_restantes if meses_restantes > 0 else None
    )

    # Fluxo do consorciado: t=0..prazo. Recebe a carta e paga o lance no
    # mês da contemplação; parcelas base até esse mês, recalculadas depois.
    fluxos = [0.0] * (prazo_meses + 1)
    for mes in range(1, prazo_meses + 1):
        fluxos[mes] -= (
            parcela_base if mes <= contemplacao_assumida else parcela_apos_lance or 0.0
        )
    fluxos[contemplacao_assumida] += valor_carta - lance
    cet_mensal = financial_math.tir(fluxos)

    meses_imobilizado = prazo_meses - contemplacao_assumida
    custo_oportunidade_lance = lance * (
        (1.0 + taxa_oportunidade_anual) ** (meses_imobilizado / 12.0) - 1.0
    )

    return {
        "valor_carta": valor_carta,
        "prazo_meses": prazo_meses,
        "custo_financeiro_total": custo_financeiro_total,
        "total_a_pagar": total_a_pagar,
        "custo_sobre_carta_fracao": (
            taxa_administracao_total_fracao + fundo_reserva_fracao
        ),
        "total_sobre_carta_fracao": total_a_pagar / valor_carta,
        "parcela_mensal_base": parcela_base,
        "lance": lance,
        "meses_ate_contemplacao_informado": meses_ate_contemplacao,
        "meses_ate_contemplacao_assumido": contemplacao_assumida,
        "saldo_na_contemplacao": saldo_na_contemplacao,
        "saldo_apos_lance": saldo_apos_lance,
        "parcela_mensal_apos_lance": parcela_apos_lance,
        "cet_mensal_equivalente": cet_mensal,
        "cet_anual_equivalente": (
            financial_math.taxa_anual_de_mensal(cet_mensal)
            if cet_mensal is not None
            else None
        ),
        "custo_oportunidade_lance": custo_oportunidade_lance,
        "valor_futuro_lance_na_taxa_oportunidade": lance + custo_oportunidade_lance,
        "fluxos_mensais_consorciado": fluxos,
        "premissas": [
            "Taxa de administração e fundo de reserva são frações "
            "TOTAIS sobre a carta no prazo todo (0.20 = 20%), "
            "informadas pelo chamador; nenhuma taxa é presumida.",
            "Contemplação é INCERTA: sorteio e lance não garantem data. "
            "Sem meses_ate_contemplacao, o CET assume contemplação "
            "imediata (mês 0) só como cenário; o CET real depende do "
            "mês efetivo e pode ser bem diferente.",
            "Reajuste da carta e das parcelas (INCC/IPCA ou outro "
            "índice) NÃO é modelado; seguro e demais encargos só entram "
            "se já estiverem dentro das frações informadas.",
            "Lance amortiza o saldo e reduz as parcelas seguintes (o "
            "prazo não encurta neste modelo); o total nominal pago não "
            "muda com o lance — o custo do lance aqui é o de "
            "oportunidade, à taxa informada, da contemplação ao fim do "
            "prazo.",
            "CET simplificado: TIR do fluxo (carta recebida na "
            "contemplação assumida menos parcelas e lance); None se a "
            "TIR não estiver definida — não significa custo zero.",
            "Projeção a partir das premissas informadas, nunca garantia "
            "de contemplação ou de custo final.",
        ],
    }
