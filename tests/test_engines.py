"""Testes das engines: placar, cenários, caixa, giro, patrimônio,
tributos, holding e radar de vazamentos.

Rodar a partir de anti-leon-mcp/:
    .venv/bin/python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import engines
from engines import (
    cash_flow,
    economic_engine,
    holding_engine,
    money_leak_radar,
    scenario_engine,
    tax_comparator,
    wealth_engine,
    working_capital,
)


class TestPlacarDoCaixa(unittest.TestCase):
    def test_placar_sem_desconto(self):
        placar = economic_engine.placar_do_caixa(
            investimento_inicial=12000,
            economia_mensal=2000,
            custos_recorrentes_mensais=500,
            horizonte_meses=24,
            taxa_desconto_anual=0.0,
        )
        self.assertEqual(placar["fluxo_mensal_liquido"], 1500)
        self.assertEqual(placar["economia_anual_liquida"], 18000)
        self.assertEqual(placar["primeiro_ano_liquido"], 6000)
        self.assertEqual(placar["acumulado_horizonte"], 24000)
        self.assertEqual(placar["payback_meses"], 8.0)
        self.assertEqual(placar["payback_descontado_meses"], 8.0)
        self.assertAlmostEqual(placar["roi_horizonte"], 2.0)  # fração: 200%
        self.assertAlmostEqual(placar["vpl"], 24000)
        self.assertIsNotNone(placar["tir_mensal"])
        self.assertTrue(placar["premissas"])

    def test_placar_com_desconto_vpl_menor(self):
        sem = economic_engine.placar_do_caixa(12000, 2000, 500, 24, 0.0)
        com = economic_engine.placar_do_caixa(12000, 2000, 500, 24, 0.12)
        self.assertLess(com["vpl"], sem["vpl"])
        self.assertGreater(com["payback_descontado_meses"], com["payback_meses"])

    def test_fluxo_negativo_sem_payback_nem_tir(self):
        placar = economic_engine.placar_do_caixa(10000, 400, 500, 12, 0.0)
        self.assertLess(placar["fluxo_mensal_liquido"], 0)
        self.assertIsNone(placar["payback_meses"])
        self.assertIsNone(placar["tir_mensal"])
        self.assertLess(placar["vpl"], 0)

    def test_analisar_cenario_traz_fluxos(self):
        resultado = economic_engine.analisar_cenario(12000, 2000, 500, 24, 0.0)
        self.assertEqual(len(resultado["fluxos_mensais"]), 25)  # t=0 + 24 meses
        self.assertEqual(resultado["fluxos_mensais"][0], -12000)
        self.assertIn("placar_do_caixa", resultado)


class TestCenarios(unittest.TestCase):
    def test_multiplicadores_padrao(self):
        cenarios = scenario_engine.gerar_cenarios(
            {
                "investimento_inicial": 10000,
                "economia_mensal": 2000,
                "custos_recorrentes_mensais": 500,
                "horizonte_meses": 24,
            }
        )
        self.assertEqual(set(cenarios), {"base", "otimista", "pessimista"})
        vpl = {n: c["placar_do_caixa"]["vpl"] for n, c in cenarios.items()}
        self.assertGreater(vpl["otimista"], vpl["base"])
        self.assertLess(vpl["pessimista"], vpl["base"])
        ranking = scenario_engine.ranking_cenarios(cenarios)
        self.assertEqual(ranking[0]["cenario"], "otimista")
        self.assertEqual(ranking[-1]["cenario"], "pessimista")

    def test_multiplicador_customizado_e_validacao(self):
        cenarios = scenario_engine.gerar_cenarios(
            {"investimento_inicial": 10000, "economia_mensal": 1000},
            {"dobro": {"economia_mensal": 2.0}},
        )
        self.assertEqual(
            cenarios["dobro"]["placar_do_caixa"]["economia_mensal_bruta"], 2000
        )
        with self.assertRaises(ValueError):
            scenario_engine.gerar_cenarios(
                {"investimento_inicial": 1, "economia_mensal": 1},
                {"x": {"horizonte_meses": 2.0}},
            )


class TestFluxoCaixaEGiro(unittest.TestCase):
    def test_projecao_e_resumo(self):
        projecao = cash_flow.projetar_fluxo_caixa(1000, 5000, 5500, meses=4)
        self.assertEqual([p["saldo_acumulado"] for p in projecao],
                         [500, 0, -500, -1000])
        resumo = cash_flow.resumo_fluxo_caixa(projecao)
        self.assertEqual(resumo["menor_saldo"], -1000)
        self.assertEqual(resumo["meses_negativos"], 2)
        self.assertEqual(cash_flow.necessidade_de_caixa(projecao), 1000)

    def test_projecao_sequencias(self):
        projecao = cash_flow.projetar_fluxo_caixa(0, [100, 200], [50, 50], meses=2)
        self.assertEqual(projecao[-1]["saldo_acumulado"], 200)
        with self.assertRaises(ValueError):
            cash_flow.projetar_fluxo_caixa(0, [100], 50, meses=2)

    def test_ciclo_e_capital_de_giro(self):
        self.assertEqual(working_capital.ciclo_financeiro_dias(45, 30, 30), 45)
        # custo diário 30000/30=1000 x 45 dias
        self.assertEqual(working_capital.capital_de_giro_por_ciclo(30000, 45), 45000)
        self.assertEqual(working_capital.capital_de_giro_por_ciclo(30000, -10), 0.0)
        self.assertEqual(working_capital.capital_de_giro_reserva(20000, 3), 60000)

    def test_colchao_split_payment(self):
        # 100 mil/mês x 28% retidos na liquidação = 28 mil de float que some
        self.assertAlmostEqual(working_capital.colchao_split_payment(100000, 0.28), 28000)
        with self.assertRaises(ValueError):
            working_capital.colchao_split_payment(100000, 28)  # 28 não é fração

    def test_analise_capital_de_giro(self):
        analise = working_capital.analisar_capital_de_giro(
            custo_operacional_mensal=30000,
            prazo_recebimento_dias=45,
            prazo_estoque_dias=30,
            prazo_pagamento_dias=30,
            faturamento_mensal=100000,
            aliquota_split=0.28,
        )
        self.assertEqual(analise["capital_de_giro_ciclo"], 45000)
        self.assertAlmostEqual(analise["colchao_split_payment"], 28000)
        # max(45000 + 28000, reserva 90000) = 90000 (reserva é piso)
        self.assertEqual(analise["capital_recomendado"], 90000)
        self.assertTrue(analise["premissas"])


class TestPatrimonio(unittest.TestCase):
    def test_projecao_sem_taxa(self):
        projecao = wealth_engine.projetar_patrimonio(10000, 1000, 0.0, anos=2)
        self.assertEqual(projecao[-1]["patrimonio"], 10000 + 24000)
        self.assertEqual(projecao[-1]["rendimento_acumulado"], 0)

    def test_projecao_com_taxa_e_aporte_necessario(self):
        final = wealth_engine.patrimonio_final(0, 1000, 0.12, anos=10)
        self.assertGreater(final, 120000)  # aportes somam 120 mil
        aporte = wealth_engine.aporte_necessario(final, 0, 0.12, anos=10)
        self.assertAlmostEqual(aporte, 1000, places=6)
        self.assertEqual(wealth_engine.aporte_necessario(1000, 5000, 0.12, 10), 0.0)


class TestComparadorTributario(unittest.TestCase):
    def test_folha_sem_credito(self):
        regimes = [
            {"nome": "com_credito", "aliquota": 0.28, "gera_credito_insumos": True}
        ]
        sem_folha = tax_comparator.comparar_regimes(
            1_000_000, regimes, folha_anual=0,
            insumos_creditaveis_anuais=400_000, aliquota_credito=0.28,
        )
        com_folha = tax_comparator.comparar_regimes(
            1_000_000, regimes, folha_anual=500_000,
            insumos_creditaveis_anuais=400_000, aliquota_credito=0.28,
        )
        # Folha maior NÃO reduz imposto: crédito é só sobre insumos.
        self.assertEqual(
            sem_folha["resultados"][0]["imposto_liquido_anual"],
            com_folha["resultados"][0]["imposto_liquido_anual"],
        )
        resultado = com_folha["resultados"][0]
        self.assertEqual(resultado["credito_folha_anual"], 0.0)
        self.assertAlmostEqual(resultado["credito_insumos_anual"], 112000)
        self.assertAlmostEqual(resultado["imposto_liquido_anual"], 280000 - 112000)
        self.assertAlmostEqual(resultado["carga_efetiva"], 0.168)

    def test_split_sem_dupla_deducao(self):
        base = [{"nome": "regime", "aliquota": 0.20}]
        com_split = [
            {"nome": "regime", "aliquota": 0.20,
             "recolhimento_via_split_fracao": 1.0}
        ]
        custo_base = tax_comparator.comparar_regimes(500_000, base)
        custo_split = tax_comparator.comparar_regimes(500_000, com_split)
        # Recolher 100% via split não aumenta o custo total.
        self.assertEqual(
            custo_base["resultados"][0]["custo_total_anual"],
            custo_split["resultados"][0]["custo_total_anual"],
        )
        self.assertEqual(
            custo_split["resultados"][0]["recolhido_via_split_anual"], 100000
        )

    def test_ranking_e_cargas(self):
        comparacao = tax_comparator.comparar_cargas(
            1_000_000, {"atual": 0.18, "novo": 0.14}
        )
        self.assertEqual(comparacao["melhor_regime"], "novo")
        self.assertEqual(comparacao["diferenca_melhor_pior_anual"], 40000)
        self.assertTrue(comparacao["premissas"])

    def test_credito_limitado_ao_imposto_bruto(self):
        comparacao = tax_comparator.comparar_regimes(
            100_000,
            [{"nome": "x", "aliquota": 0.10, "creditos_fixos_anuais": 50000}],
        )
        resultado = comparacao["resultados"][0]
        self.assertEqual(resultado["imposto_liquido_anual"], 0.0)
        self.assertEqual(resultado["creditos_excedentes_anual"], 40000)


class TestHolding(unittest.TestCase):
    def test_locacao(self):
        resultado = holding_engine.comparar_holding_locacao(
            aluguel_mensal=10000,
            aliquota_pf=0.275,
            aliquota_holding=0.11,
            custo_manutencao_holding_anual=6000,
            custo_constituicao=15000,
            anos=10,
        )
        self.assertEqual(resultado["imposto_pf_anual"], 33000)
        self.assertEqual(resultado["imposto_holding_anual"], 13200)
        self.assertEqual(resultado["economia_imposto_anual"], 19800)
        placar = resultado["placar_do_caixa"]
        # fluxo líquido mensal = (19800 - 6000) / 12 = 1150
        self.assertEqual(placar["fluxo_mensal_liquido"], 1150)
        self.assertAlmostEqual(placar["payback_meses"], 15000 / 1150)
        self.assertTrue(resultado["premissas"])

    def test_sucessao_com_aliquota_residual_explicita(self):
        resultado = holding_engine.comparar_holding_sucessao(
            valor_patrimonio=2_000_000,
            aliquota_itcmd_pf=0.08,
            aliquota_sucessao_holding=0.04,
            custo_constituicao=20000,
            custo_manutencao_anual=6000,
            anos_ate_sucessao=10,
            custos_inventario_pf=30000,
        )
        self.assertEqual(resultado["custo_sucessao_pf"], 190000)
        self.assertEqual(resultado["custo_sucessao_holding"], 20000 + 60000 + 80000)
        self.assertEqual(resultado["economia_sucessao"], 30000)


class TestRadarVazamentos(unittest.TestCase):
    def test_ranking_por_recuperavel_anual(self):
        radar = money_leak_radar.radar_vazamentos(
            [
                {"nome": "assinaturas", "custo_mensal": 300},
                {"nome": "taxas_bancarias", "custo_mensal": 500,
                 "recuperavel_fracao": 0.5},
                {"nome": "retrabalho", "custo_mensal": 1000,
                 "recuperavel_fracao": 0.8},
            ],
            margem_liquida=0.10,
        )
        nomes = [item["nome"] for item in radar["itens"]]
        # recuperável/ano: retrabalho 9600 > assinaturas 3600 > taxas 3000
        self.assertEqual(nomes, ["retrabalho", "assinaturas", "taxas_bancarias"])
        self.assertEqual(radar["total_custo_mensal"], 1800)
        self.assertEqual(radar["total_custo_anual"], 21600)
        self.assertEqual(radar["total_recuperavel_anual"], 9600 + 3600 + 3000)
        self.assertEqual(
            radar["faturamento_equivalente_recuperavel_anual"], 162000
        )
        participacoes = sum(i["participacao_fracao"] for i in radar["itens"])
        self.assertAlmostEqual(participacoes, 1.0)


class TestPacote(unittest.TestCase):
    def test_exports_do_init(self):
        for nome in engines.__all__:
            self.assertTrue(hasattr(engines, nome), nome)
        self.assertAlmostEqual(engines.pct_para_fracao(28.0), 0.28)


if __name__ == "__main__":
    unittest.main()
