"""Engines financeiras do ANTI LEON — cálculos puros, sem I/O.

CONVENÇÃO DE TAXAS: fração decimal em todo o pacote (0.28 = 28%).
Pontos percentuais (28.0) só com sufixo ``_pct`` ou via
``pct_para_fracao`` / ``fracao_para_pct``.

Módulos:
    financial_math   núcleo (VPL, TIR, payback, ROI, IPCA, CDI base 252)
    annual_savings   economia anual, custo da inércia, faturamento equiv.
    economic_engine  cenário -> placar do caixa
    scenario_engine  base/otimista/pessimista por multiplicadores
    cash_flow        projeção de caixa mensal
    working_capital  capital de giro, ciclo, colchão do split payment
    wealth_engine    projeção de patrimônio com aportes
    tax_comparator   regimes/cargas (folha sem crédito, split sem dupla
                     dedução), alíquotas sempre informadas
    holding_engine   holding vs. PF (locação/sucessão), premissas explícitas
    money_leak_radar vazamentos mensais -> anual, ranking por recuperável
    valuation_engine múltiplos (receita/EBITDA) + DCF/Gordon, faixa e equity
    auction_engine   leilão: deságio, margem, yield e lance máximo
    consortium_engine consórcio: custo total, CET (TIR) e custo do lance
    operations_engine folha real, precificação por margem, PF vs. PJ
"""

from . import (
    annual_savings,
    auction_engine,
    cash_flow,
    consortium_engine,
    economic_engine,
    financial_math,
    holding_engine,
    money_leak_radar,
    operations_engine,
    scenario_engine,
    tax_comparator,
    valuation_engine,
    wealth_engine,
    working_capital,
)
from .annual_savings import (
    custo_da_inercia,
    economia_acumulada,
    economia_anual,
    economia_mensal,
    faturamento_equivalente,
    resumo_economia,
)
from .auction_engine import analisar_leilao
from .cash_flow import necessidade_de_caixa, projetar_fluxo_caixa, resumo_fluxo_caixa
from .consortium_engine import analisar_consorcio
from .economic_engine import analisar_cenario, placar_do_caixa
from .financial_math import (
    acumular_ipca,
    acumular_taxas,
    anualizar_cdi_diaria,
    cdi_diario_de_anual,
    corrigir_por_ipca,
    fracao_para_pct,
    payback_descontado,
    payback_simples,
    pct_para_fracao,
    roi,
    taxa_anual_de_mensal,
    taxa_mensal_de_anual,
    tir,
    valor_futuro,
    valor_presente,
    vpl,
)
from .holding_engine import comparar_holding_locacao, comparar_holding_sucessao
from .money_leak_radar import radar_vazamentos
from .operations_engine import comparar_pf_pj, custo_folha_real, precificacao_margem
from .scenario_engine import gerar_cenarios, ranking_cenarios
from .tax_comparator import carga_efetiva, comparar_cargas, comparar_regimes
from .valuation_engine import valuation_empresa
from .wealth_engine import aporte_necessario, patrimonio_final, projetar_patrimonio
from .working_capital import (
    analisar_capital_de_giro,
    capital_de_giro_por_ciclo,
    capital_de_giro_reserva,
    ciclo_financeiro_dias,
    colchao_split_payment,
)

__all__ = [
    "acumular_ipca",
    "acumular_taxas",
    "analisar_capital_de_giro",
    "analisar_cenario",
    "analisar_consorcio",
    "analisar_leilao",
    "annual_savings",
    "anualizar_cdi_diaria",
    "aporte_necessario",
    "auction_engine",
    "capital_de_giro_por_ciclo",
    "capital_de_giro_reserva",
    "carga_efetiva",
    "cash_flow",
    "cdi_diario_de_anual",
    "ciclo_financeiro_dias",
    "colchao_split_payment",
    "comparar_cargas",
    "comparar_holding_locacao",
    "comparar_holding_sucessao",
    "comparar_pf_pj",
    "comparar_regimes",
    "consortium_engine",
    "corrigir_por_ipca",
    "custo_da_inercia",
    "custo_folha_real",
    "economia_acumulada",
    "economia_anual",
    "economia_mensal",
    "economic_engine",
    "faturamento_equivalente",
    "financial_math",
    "fracao_para_pct",
    "gerar_cenarios",
    "holding_engine",
    "money_leak_radar",
    "necessidade_de_caixa",
    "operations_engine",
    "patrimonio_final",
    "payback_descontado",
    "payback_simples",
    "pct_para_fracao",
    "placar_do_caixa",
    "precificacao_margem",
    "projetar_fluxo_caixa",
    "projetar_patrimonio",
    "radar_vazamentos",
    "ranking_cenarios",
    "resumo_economia",
    "resumo_fluxo_caixa",
    "roi",
    "scenario_engine",
    "tax_comparator",
    "taxa_anual_de_mensal",
    "taxa_mensal_de_anual",
    "tir",
    "valor_futuro",
    "valor_presente",
    "valuation_empresa",
    "valuation_engine",
    "vpl",
    "wealth_engine",
    "working_capital",
]
