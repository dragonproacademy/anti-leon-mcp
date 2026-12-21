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
from .cash_flow import necessidade_de_caixa, projetar_fluxo_caixa, resumo_fluxo_caixa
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
from .auction_engine import analisar_leilao
from .consortium_engine import analisar_consorcio
from .holding_engine import comparar_holding_locacao, comparar_holding_sucessao
from .money_leak_radar import radar_vazamentos
from .operations_engine import comparar_pf_pj, custo_folha_real, precificacao_margem
from .valuation_engine import valuation_empresa
from .scenario_engine import gerar_cenarios, ranking_cenarios
from .tax_comparator import carga_efetiva, comparar_cargas, comparar_regimes
from .wealth_engine import aporte_necessario, patrimonio_final, projetar_patrimonio
from .working_capital import (
    analisar_capital_de_giro,
    capital_de_giro_por_ciclo,
    capital_de_giro_reserva,
    ciclo_financeiro_dias,
    colchao_split_payment,
)

__all__ = [
    # módulos
    "annual_savings",
    "auction_engine",
    "cash_flow",
    "consortium_engine",
    "economic_engine",
    "financial_math",
    "holding_engine",
    "money_leak_radar",
    "operations_engine",
    "scenario_engine",
    "tax_comparator",
    "valuation_engine",
    "wealth_engine",
    "working_capital",
    # financial_math
    "pct_para_fracao",
    "fracao_para_pct",
    "acumular_taxas",
    "acumular_ipca",
    "corrigir_por_ipca",
    "taxa_mensal_de_anual",
    "taxa_anual_de_mensal",
    "anualizar_cdi_diaria",
    "cdi_diario_de_anual",
    "valor_futuro",
    "valor_presente",
    "vpl",
    "tir",
    "payback_simples",
    "payback_descontado",
    "roi",
    # annual_savings
    "economia_mensal",
    "economia_anual",
    "economia_acumulada",
    "custo_da_inercia",
    "faturamento_equivalente",
    "resumo_economia",
    # economic/scenario
    "analisar_cenario",
    "placar_do_caixa",
    "gerar_cenarios",
    "ranking_cenarios",
    # cash_flow / working_capital
    "projetar_fluxo_caixa",
    "resumo_fluxo_caixa",
    "necessidade_de_caixa",
    "ciclo_financeiro_dias",
    "capital_de_giro_por_ciclo",
    "capital_de_giro_reserva",
    "colchao_split_payment",
    "analisar_capital_de_giro",
    # wealth
    "projetar_patrimonio",
    "patrimonio_final",
    "aporte_necessario",
    # tax / holding / radar
    "carga_efetiva",
    "comparar_regimes",
    "comparar_cargas",
    "comparar_holding_locacao",
    "comparar_holding_sucessao",
    "radar_vazamentos",
    # etapa 5: valuation / leilão / consórcio / operações
    "valuation_empresa",
    "analisar_leilao",
    "analisar_consorcio",
    "custo_folha_real",
    "precificacao_margem",
    "comparar_pf_pj",
]
