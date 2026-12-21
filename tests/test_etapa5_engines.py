"""Testes das engines da Etapa 5: valuation, leilão, consórcio, operações.

Todos os números esperados são conferíveis à mão (conta nos comentários).
Taxas em fração decimal (0.10 = 10%).

Rodar a partir de anti-leon-mcp/:
    .venv/bin/python -m unittest tests.test_etapa5_engines -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import engines
from engines import (
    auction_engine,
    consortium_engine,
    financial_math,
    operations_engine,
    valuation_engine,
)


class TestValuation(unittest.TestCase):
    def test_multiplos_dcf_faixa_e_equity(self):
        # Receita 1.000.000 x 2 = 2.000.000; EBITDA 200.000 x 5 = 1.000.000.
        # DCF: FCL 100.000, crescimento 0, desconto 10%, 5 anos.
        #   VP dos fluxos = 100.000 x anuidade 5 anos a 10% = 379.078,68
        #   Valor terminal (Gordon) = 100.000 / 0,10 = 1.000.000,
        #   VP = 1.000.000 / 1,10**5 = 620.921,32 -> DCF = 1.000.000 exato.
        r = valuation_engine.valuation_empresa(
            receita_anual=1_000_000,
            ebitda_anual=200_000,
            multiplo_receita=2,
            multiplo_ebitda=5,
            fluxo_caixa_livre_anual=100_000,
            crescimento_anual=0.0,
            taxa_desconto_anual=0.10,
            anos_projecao=5,
            divida_liquida=300_000,
            caixa=50_000,
        )
        ev = r["enterprise_value_por_metodo"]
        self.assertEqual(ev["multiplo_receita"], 2_000_000)
        self.assertEqual(ev["multiplo_ebitda"], 1_000_000)
        self.assertAlmostEqual(ev["dcf"], 1_000_000, places=2)
        self.assertAlmostEqual(
            r["dcf_detalhe"]["valor_presente_fluxos"], 379_078.68, places=2
        )
        self.assertAlmostEqual(r["dcf_detalhe"]["valor_terminal"], 1_000_000)
        # Faixa sobre [2.000.000, 1.000.000, 1.000.000].
        faixa = r["faixa_enterprise_value"]
        self.assertAlmostEqual(faixa["minimo"], 1_000_000, places=2)
        self.assertAlmostEqual(faixa["media"], 4_000_000 / 3)
        self.assertAlmostEqual(faixa["mediana"], 1_000_000, places=2)
        self.assertEqual(faixa["maximo"], 2_000_000)
        # Equity = EV - 300.000 + 50.000 = EV - 250.000.
        self.assertEqual(r["equity_value_por_metodo"]["multiplo_receita"], 1_750_000)
        self.assertAlmostEqual(r["faixa_equity_value"]["minimo"], 750_000, places=2)
        self.assertEqual(r["faixa_equity_value"]["maximo"], 1_750_000)
        self.assertTrue(r["premissas"])

    def test_dcf_com_crescimento_um_ano(self):
        # FCL base 100, crescimento 10%, desconto 20%, 1 ano:
        #   fluxo ano 1 = 110; VP = 110/1,20 = 91,6667
        #   terminal = 100 x 1,10**2 / (0,20-0,10) = 121/0,10 = 1.210
        #   VP terminal = 1.210/1,20 = 1.008,3333 -> DCF = 1.100 exato.
        r = valuation_engine.valuation_empresa(
            receita_anual=0,
            ebitda_anual=0,
            multiplo_receita=1,
            multiplo_ebitda=1,
            fluxo_caixa_livre_anual=100,
            crescimento_anual=0.10,
            taxa_desconto_anual=0.20,
            anos_projecao=1,
        )
        self.assertAlmostEqual(r["dcf_detalhe"]["fluxos_projetados"][0], 110)
        self.assertAlmostEqual(r["dcf_detalhe"]["valor_terminal"], 1_210)
        self.assertAlmostEqual(r["enterprise_value_por_metodo"]["dcf"], 1_100, places=6)
        # EBITDA zero: método inválido explicado, fora da faixa.
        self.assertIsNone(r["enterprise_value_por_metodo"]["multiplo_ebitda"])
        self.assertIn("multiplo_ebitda", r["metodos_invalidos"])

    def test_gordon_invalido_dcf_none_explicado(self):
        # Desconto (5%) <= crescimento (10%): Gordon não vale -> DCF None,
        # faixa só com os dois múltiplos [2.000.000, 1.000.000].
        r = valuation_engine.valuation_empresa(
            receita_anual=1_000_000,
            ebitda_anual=200_000,
            multiplo_receita=2,
            multiplo_ebitda=5,
            fluxo_caixa_livre_anual=100_000,
            crescimento_anual=0.10,
            taxa_desconto_anual=0.05,
        )
        self.assertIsNone(r["enterprise_value_por_metodo"]["dcf"])
        self.assertIn("dcf", r["metodos_invalidos"])
        self.assertEqual(r["faixa_enterprise_value"]["media"], 1_500_000)
        self.assertEqual(r["faixa_enterprise_value"]["mediana"], 1_500_000)

    def test_validacoes(self):
        base = {
            "receita_anual": 1_000_000,
            "ebitda_anual": 200_000,
            "multiplo_receita": 2,
            "multiplo_ebitda": 5,
            "fluxo_caixa_livre_anual": 100_000,
            "crescimento_anual": 0.05,
            "taxa_desconto_anual": 0.12,
        }
        for alteracao in [
            {"receita_anual": -1},
            {"multiplo_receita": 0},
            {"multiplo_ebitda": -3},
            {"crescimento_anual": -1},
            {"taxa_desconto_anual": -1},
            {"anos_projecao": 0},
            {"anos_projecao": 2.5},
            {"divida_liquida": -1},
            {"caixa": -1},
        ]:
            with self.assertRaises(ValueError, msg=str(alteracao)):
                valuation_engine.valuation_empresa(**{**base, **alteracao})


class TestLeilao(unittest.TestCase):
    def test_analise_completa(self):
        # Avaliação 400k, lance 300k, custos 10k+15k+5k=30k, mercado 500k.
        # Deságio avaliação = 1-300/400 = 25%; mercado = 1-300/500 = 40%.
        # Custo total 330k; margem bruta 500-330 = 170k (34% da referência).
        # Imposto simplificado 15% x 170k = 25,5k; líquida 144,5k (28,9%).
        # Renda líquida 3.000-500 = 2.500; yield mensal 2.500/330.000.
        # Lance máximo p/ margem líquida 20% da referência:
        #   500k - 30k - 100k/0,85 = 470k - 117.647,06 = 352.352,94.
        r = auction_engine.analisar_leilao(
            valor_avaliacao=400_000,
            lance=300_000,
            custos_adicionais={"itbi": 10_000, "comissao": 15_000, "outros": 5_000},
            valor_mercado_estimado=500_000,
            renda_mensal_esperada=3_000,
            custos_mensais=500,
            ganho_capital_aliquota=0.15,
            margem_alvo_fracao=0.20,
        )
        self.assertEqual(r["custos_adicionais_total"], 30_000)
        self.assertEqual(r["custo_total"], 330_000)
        self.assertAlmostEqual(r["desagio_sobre_avaliacao"], 0.25)
        self.assertAlmostEqual(r["desagio_sobre_mercado"], 0.40)
        self.assertEqual(r["margem_potencial_bruta"], 170_000)
        self.assertAlmostEqual(r["margem_bruta_fracao_sobre_referencia"], 0.34)
        self.assertEqual(r["imposto_ganho_capital_simplificado"], 25_500)
        self.assertEqual(r["margem_potencial_liquida"], 144_500)
        self.assertAlmostEqual(r["margem_liquida_fracao_sobre_referencia"], 0.289)
        self.assertEqual(r["renda_liquida_mensal"], 2_500)
        self.assertAlmostEqual(r["yield_liquido_mensal"], 2_500 / 330_000)
        self.assertAlmostEqual(r["yield_liquido_anual_simples"], 12 * 2_500 / 330_000)
        self.assertAlmostEqual(r["lance_maximo_para_margem_alvo"], 352_352.94, places=2)
        self.assertFalse(r["lance_maximo_inviavel"])
        self.assertTrue(r["premissas"])

    def test_custos_como_total_e_sem_mercado(self):
        # Sem mercado estimado, a referência é a avaliação (400k).
        # Lance 300k + custos 20k = 320k; margem bruta 80k; sem alíquota
        # informada, líquida = bruta. Sem margem alvo, lance máximo None.
        r = auction_engine.analisar_leilao(400_000, 300_000, 20_000)
        self.assertEqual(r["base_referencia_margem"], "valor_avaliacao")
        self.assertIsNone(r["desagio_sobre_mercado"])
        self.assertEqual(r["margem_potencial_bruta"], 80_000)
        self.assertEqual(r["margem_potencial_liquida"], 80_000)
        self.assertIsNone(r["lance_maximo_para_margem_alvo"])
        self.assertIsNotNone(r["lance_maximo_motivo"])

    def test_lance_maximo_inviavel(self):
        # Referência 100k, custos 90k, margem alvo 20% sem imposto:
        # lance máximo bruto = 100k - 90k - 20k = -10k -> 0 inviável.
        r = auction_engine.analisar_leilao(
            100_000, 50_000, 90_000, margem_alvo_fracao=0.20
        )
        self.assertEqual(r["lance_maximo_para_margem_alvo"], 0.0)
        self.assertTrue(r["lance_maximo_inviavel"])

    def test_validacoes(self):
        with self.assertRaises(ValueError):
            auction_engine.analisar_leilao(0, 100, 0)
        with self.assertRaises(ValueError):
            auction_engine.analisar_leilao(100_000, -1, 0)
        with self.assertRaises(ValueError):
            auction_engine.analisar_leilao(100_000, 50_000, {"itbi": -1})
        with self.assertRaises(ValueError):
            auction_engine.analisar_leilao(100_000, 50_000, -1)
        with self.assertRaises(ValueError):
            auction_engine.analisar_leilao(
                100_000, 50_000, 0, ganho_capital_aliquota=1.5
            )
        with self.assertRaises(ValueError):
            auction_engine.analisar_leilao(
                100_000, 50_000, 0, margem_alvo_fracao=1
            )
        with self.assertRaises(ValueError):
            auction_engine.analisar_leilao(
                100_000, 50_000, 0, valor_mercado_estimado=0
            )


class TestConsorcio(unittest.TestCase):
    def test_custo_total_e_parcela(self):
        # Carta 120k, adm 20% + fundo 5% = 25% -> custo 30k, total 150k,
        # parcela 150k/12 = 12.500. Contemplação assumida mês 0.
        r = consortium_engine.analisar_consorcio(
            valor_carta=120_000,
            taxa_administracao_total_fracao=0.20,
            fundo_reserva_fracao=0.05,
            prazo_meses=12,
        )
        self.assertEqual(r["custo_financeiro_total"], 30_000)
        self.assertEqual(r["total_a_pagar"], 150_000)
        self.assertAlmostEqual(r["custo_sobre_carta_fracao"], 0.25)
        self.assertEqual(r["parcela_mensal_base"], 12_500)
        self.assertEqual(r["meses_ate_contemplacao_assumido"], 0)
        # CET mensal: TIR de +120k hoje e -12.500 x 12 -> entre 3% e 4%
        # ao mês, e o VPL do fluxo nessa taxa é ~0.
        cet = r["cet_mensal_equivalente"]
        self.assertTrue(0.03 < cet < 0.04)
        self.assertAlmostEqual(
            financial_math.vpl(cet, r["fluxos_mensais_consorciado"]), 0, places=4
        )
        self.assertTrue(r["premissas"])

    def test_cet_exato_um_mes(self):
        # Carta 1.000, adm 10%, fundo 0, prazo 1: paga 1.100 em 1 mês
        # recebendo 1.000 hoje -> CET mensal exato de 10%.
        r = consortium_engine.analisar_consorcio(1_000, 0.10, 0.0, 1)
        self.assertEqual(r["total_a_pagar"], 1_100)
        self.assertAlmostEqual(r["cet_mensal_equivalente"], 0.10, places=8)

    def test_lance_amortiza_e_custo_oportunidade(self):
        # Carta 120k, total 150k, lance 30k no mês 0: saldo 120k,
        # parcela após lance 120k/12 = 10k. Taxa de oportunidade 10% a.a.
        # por 12 meses -> custo de oportunidade 30k x 10% = 3k.
        r = consortium_engine.analisar_consorcio(
            valor_carta=120_000,
            taxa_administracao_total_fracao=0.20,
            fundo_reserva_fracao=0.05,
            prazo_meses=12,
            lance=30_000,
            taxa_oportunidade_anual=0.10,
            meses_ate_contemplacao=0,
        )
        self.assertEqual(r["saldo_apos_lance"], 120_000)
        self.assertEqual(r["parcela_mensal_apos_lance"], 10_000)
        self.assertAlmostEqual(r["custo_oportunidade_lance"], 3_000)
        self.assertAlmostEqual(r["valor_futuro_lance_na_taxa_oportunidade"], 33_000)

    def test_contemplacao_no_meio(self):
        # Total 150k, parcela base 12.500. Mês 6: já pagou 75k, saldo 75k;
        # lance 15k -> saldo 60k em 6 meses -> parcela de 10k.
        r = consortium_engine.analisar_consorcio(
            valor_carta=120_000,
            taxa_administracao_total_fracao=0.20,
            fundo_reserva_fracao=0.05,
            prazo_meses=12,
            lance=15_000,
            meses_ate_contemplacao=6,
        )
        self.assertEqual(r["saldo_na_contemplacao"], 75_000)
        self.assertEqual(r["saldo_apos_lance"], 60_000)
        self.assertEqual(r["parcela_mensal_apos_lance"], 10_000)
        # Total nominal pago continua 150k:
        # 6 x 12.500 (antes) + lance 15.000 + 6 x 10.000 (depois) = 150.000.
        pago = 6 * r["parcela_mensal_base"] + 15_000 + 6 * r["parcela_mensal_apos_lance"]
        self.assertEqual(pago, 150_000)

    def test_validacoes(self):
        with self.assertRaises(ValueError):
            consortium_engine.analisar_consorcio(0, 0.20, 0.05, 12)
        with self.assertRaises(ValueError):
            consortium_engine.analisar_consorcio(120_000, -0.20, 0.05, 12)
        with self.assertRaises(ValueError):
            consortium_engine.analisar_consorcio(120_000, 0.20, 0.05, 0)
        with self.assertRaises(ValueError):
            consortium_engine.analisar_consorcio(
                120_000, 0.20, 0.05, 12, meses_ate_contemplacao=13
            )
        with self.assertRaises(ValueError):
            # Lance maior que o saldo no mês 6 (75k).
            consortium_engine.analisar_consorcio(
                120_000, 0.20, 0.05, 12, lance=80_000, meses_ate_contemplacao=6
            )
        with self.assertRaises(ValueError):
            consortium_engine.analisar_consorcio(
                120_000, 0.20, 0.05, 12, taxa_oportunidade_anual=-0.10
            )


class TestOperacoes(unittest.TestCase):
    def test_custo_folha_real(self):
        # Salário 5.000; encargos 28% = 1.400; provisões 20% = 1.000;
        # benefícios 800 -> custo 8.200/mês, 98.400/ano, 1,64x o salário.
        r = operations_engine.custo_folha_real(5_000, 0.28, 800, 0.20)
        self.assertAlmostEqual(r["encargos_valor_mensal"], 1_400)
        self.assertEqual(r["provisoes_valor_mensal"], 1_000)
        self.assertAlmostEqual(r["custo_mensal_real"], 8_200)
        self.assertAlmostEqual(r["custo_anual_real"], 98_400)
        self.assertAlmostEqual(r["multiplicador_sobre_salario"], 1.64)
        self.assertTrue(r["premissas"])

    def test_precificacao_margem(self):
        # Custo 60; margem 20% + impostos 10% + taxas 10% = 40% do preço;
        # divisor 0,60 -> preço 100. Margem 20, impostos 10, taxas 10.
        r = operations_engine.precificacao_margem(60, 0.20, 0.10, 0.10)
        self.assertAlmostEqual(r["preco_venda"], 100)
        self.assertAlmostEqual(r["markup_divisor"], 0.60)
        self.assertAlmostEqual(r["margem_valor"], 20)
        self.assertAlmostEqual(r["impostos_valor"], 10)
        self.assertAlmostEqual(r["taxas_valor"], 10)
        self.assertAlmostEqual(r["markup_sobre_custo"], 100 / 60)
        self.assertTrue(r["premissas"])

    def test_precificacao_soma_maior_igual_um_erro(self):
        # 50% + 30% + 20% = 100% do preço: sem preço finito -> erro.
        with self.assertRaises(ValueError):
            operations_engine.precificacao_margem(60, 0.50, 0.30, 0.20)
        with self.assertRaises(ValueError):
            operations_engine.precificacao_margem(60, 0.60, 0.30, 0.20)

    def test_comparar_pf_pj(self):
        # Receita 20.000. PF 25% = 5.000 -> líquido 15.000.
        # PJ: 10% = 2.000 + custo 1.000 + pró-labore 2.000 x 20% = 400
        #     -> custo total 3.400 -> líquido 16.600 (carga 17%).
        # Diferença PJ-PF = +1.600/mês = +19.200/ano.
        r = operations_engine.comparar_pf_pj(
            receita_mensal=20_000,
            aliquota_pf=0.25,
            aliquota_pj=0.10,
            custo_pj_mensal=1_000,
            pro_labore_mensal=2_000,
            aliquota_pro_labore=0.20,
        )
        self.assertEqual(r["imposto_pf_mensal"], 5_000)
        self.assertEqual(r["liquido_pf_mensal"], 15_000)
        self.assertEqual(r["imposto_pj_mensal"], 2_000)
        self.assertEqual(r["imposto_pro_labore_mensal"], 400)
        self.assertEqual(r["custo_total_pj_mensal"], 3_400)
        self.assertEqual(r["liquido_pj_mensal"], 16_600)
        self.assertAlmostEqual(r["carga_efetiva_pj"], 0.17)
        self.assertEqual(r["diferenca_liquido_pj_menos_pf_mensal"], 1_600)
        self.assertEqual(r["diferenca_liquido_pj_menos_pf_anual"], 19_200)
        self.assertEqual(r["melhor_opcao_nas_premissas"], "pj")
        self.assertTrue(r["premissas"])

    def test_comparar_pf_pj_pf_melhor_e_empate(self):
        # PF 5% de 10.000 = 500; PJ 10% = 1.000 + custo 500 -> PF vence.
        r = operations_engine.comparar_pf_pj(10_000, 0.05, 0.10, 500)
        self.assertEqual(r["melhor_opcao_nas_premissas"], "pf")
        self.assertEqual(r["diferenca_liquido_pj_menos_pf_mensal"], -1_000)
        # Alíquotas iguais e custo zero -> empate.
        r = operations_engine.comparar_pf_pj(10_000, 0.10, 0.10, 0)
        self.assertEqual(r["melhor_opcao_nas_premissas"], "empate")

    def test_validacoes(self):
        with self.assertRaises(ValueError):
            operations_engine.custo_folha_real(-1, 0.28, 800, 0.20)
        with self.assertRaises(ValueError):
            operations_engine.custo_folha_real(5_000, -0.28, 800, 0.20)
        with self.assertRaises(ValueError):
            operations_engine.precificacao_margem(-60, 0.20, 0.10, 0.10)
        with self.assertRaises(ValueError):
            operations_engine.precificacao_margem(60, 1.20, 0.10, 0.10)
        with self.assertRaises(ValueError):
            operations_engine.comparar_pf_pj(20_000, 1.25, 0.10, 1_000)
        with self.assertRaises(ValueError):
            operations_engine.comparar_pf_pj(20_000, 0.25, -0.10, 1_000)
        with self.assertRaises(ValueError):
            operations_engine.comparar_pf_pj(-20_000, 0.25, 0.10, 1_000)


class TestExports(unittest.TestCase):
    def test_modulos_e_funcoes_exportados(self):
        for modulo in [
            "valuation_engine",
            "auction_engine",
            "consortium_engine",
            "operations_engine",
        ]:
            self.assertIn(modulo, engines.__all__)
            self.assertTrue(hasattr(engines, modulo))
        for funcao in [
            "valuation_empresa",
            "analisar_leilao",
            "analisar_consorcio",
            "custo_folha_real",
            "precificacao_margem",
            "comparar_pf_pj",
        ]:
            self.assertIn(funcao, engines.__all__)
            self.assertTrue(callable(getattr(engines, funcao)))


if __name__ == "__main__":
    unittest.main()
