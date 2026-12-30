"""Holding vs. pessoa física — comparações simplificadas com premissas.

Taxas/alíquotas em fração decimal (0.28 = 28%); ver
``engines.financial_math``. Nenhuma alíquota é presumida: todas são
informadas pelo chamador. Isto é simulação aritmética, não parecer
jurídico/tributário — validar estrutura com advogado e contador.
"""

from __future__ import annotations

from . import economic_engine, financial_math

__all__ = ["comparar_holding_locacao", "comparar_holding_sucessao"]


def _validar_aliquota(valor: float, nome: str) -> None:
    if not 0 <= valor <= 1:
        raise ValueError(f"{nome} deve ser fração em [0, 1]; ex.: 0.28 = 28%")


def comparar_holding_locacao(
    aluguel_mensal: float,
    aliquota_pf: float,
    aliquota_holding: float,
    custo_manutencao_holding_anual: float = 0.0,
    custo_constituicao: float = 0.0,
    anos: int = 10,
    taxa_desconto_anual: float = 0.0,
) -> dict:
    """Custo/benefício de receber aluguel via holding vs. pessoa física.

    Imposto anual simplificado = aluguel anual x alíquota informada, nos
    dois lados. A economia mensal bruta (diferença de imposto/12) e a
    manutenção da holding alimentam o placar do caixa do motor econômico
    (payback da constituição, ROI, VPL).
    """
    for nome, valor in [
        ("aluguel_mensal", aluguel_mensal),
        ("aliquota_pf", aliquota_pf),
        ("aliquota_holding", aliquota_holding),
        ("custo_manutencao_holding_anual", custo_manutencao_holding_anual),
        ("custo_constituicao", custo_constituicao),
        ("taxa_desconto_anual", taxa_desconto_anual),
    ]:
        financial_math.validar_numero_finito(valor, nome)
    if aluguel_mensal < 0 or custo_manutencao_holding_anual < 0 or custo_constituicao < 0:
        raise ValueError("aluguel e custos devem ser >= 0")
    financial_math.validar_horizonte_anos(anos, minimo=1)
    anos = int(anos)
    _validar_aliquota(aliquota_pf, "aliquota_pf")
    _validar_aliquota(aliquota_holding, "aliquota_holding")

    aluguel_anual = aluguel_mensal * 12
    imposto_pf_anual = aluguel_anual * aliquota_pf
    imposto_holding_anual = aluguel_anual * aliquota_holding
    economia_imposto_anual = imposto_pf_anual - imposto_holding_anual

    placar = economic_engine.placar_do_caixa(
        investimento_inicial=custo_constituicao,
        economia_mensal=economia_imposto_anual / 12,
        custos_recorrentes_mensais=custo_manutencao_holding_anual / 12,
        horizonte_meses=anos * 12,
        taxa_desconto_anual=taxa_desconto_anual,
    )
    return {
        "aluguel_anual": aluguel_anual,
        "imposto_pf_anual": imposto_pf_anual,
        "imposto_holding_anual": imposto_holding_anual,
        "economia_imposto_anual": economia_imposto_anual,
        "custo_manutencao_holding_anual": custo_manutencao_holding_anual,
        "custo_constituicao": custo_constituicao,
        "placar_do_caixa": placar,
        "premissas": [
            "Alíquotas informadas pelo chamador (fração: 0.28 = 28%); "
            "nenhuma alíquota de PF ou holding é presumida.",
            "Imposto simplificado sobre o aluguel bruto anual, sem "
            "deduções, vacância, reajuste de aluguel ou depreciação.",
            "Não inclui ITBI na integralização, ganho de capital, ITCMD "
            "nem distribuição de lucros — incluir nos custos se aplicável.",
            "Simulação aritmética; validar com advogado/contador antes "
            "de constituir a holding.",
        ],
    }


def comparar_holding_sucessao(
    valor_patrimonio: float,
    aliquota_itcmd_pf: float,
    aliquota_sucessao_holding: float,
    custo_constituicao: float = 0.0,
    custo_manutencao_anual: float = 0.0,
    anos_ate_sucessao: int = 10,
    custos_inventario_pf: float = 0.0,
) -> dict:
    """Custo sucessório simplificado: inventário na PF vs. via holding.

    ``aliquota_sucessao_holding`` é a alíquota residual que ainda incide
    na transmissão via holding (ex.: ITCMD sobre doação de quotas),
    informada explicitamente: holding NÃO elimina ITCMD automaticamente,
    e esta função não presume que elimine.
    """
    for nome, valor in [
        ("valor_patrimonio", valor_patrimonio),
        ("aliquota_itcmd_pf", aliquota_itcmd_pf),
        ("aliquota_sucessao_holding", aliquota_sucessao_holding),
        ("custo_constituicao", custo_constituicao),
        ("custo_manutencao_anual", custo_manutencao_anual),
        ("custos_inventario_pf", custos_inventario_pf),
    ]:
        financial_math.validar_numero_finito(valor, nome)
    financial_math.validar_horizonte_anos(anos_ate_sucessao, "anos_ate_sucessao")
    if valor_patrimonio < 0 or custo_constituicao < 0 or custo_manutencao_anual < 0:
        raise ValueError("patrimônio e custos devem ser >= 0")
    if custos_inventario_pf < 0 or anos_ate_sucessao < 0:
        raise ValueError("custos_inventario_pf e anos_ate_sucessao devem ser >= 0")
    _validar_aliquota(aliquota_itcmd_pf, "aliquota_itcmd_pf")
    _validar_aliquota(aliquota_sucessao_holding, "aliquota_sucessao_holding")

    custo_pf = valor_patrimonio * aliquota_itcmd_pf + custos_inventario_pf
    custo_holding = (
        custo_constituicao
        + custo_manutencao_anual * anos_ate_sucessao
        + valor_patrimonio * aliquota_sucessao_holding
    )
    return {
        "valor_patrimonio": valor_patrimonio,
        "custo_sucessao_pf": custo_pf,
        "custo_sucessao_holding": custo_holding,
        "economia_sucessao": custo_pf - custo_holding,
        "anos_ate_sucessao": anos_ate_sucessao,
        "premissas": [
            "Alíquotas informadas pelo chamador (fração: 0.28 = 28%), "
            "incluindo a residual na holding — holding não elimina "
            "ITCMD automaticamente.",
            "Patrimônio constante até a sucessão, sem valorização, "
            "desconto a valor presente ou usufruto.",
            "Manutenção da holding somada sem desconto pelos anos até a "
            "sucessão; custos de inventário da PF só entram se informados.",
            "Simulação aritmética simplificada; validar com advogado/"
            "contador (regras variam por estado e estrutura).",
        ],
    }
