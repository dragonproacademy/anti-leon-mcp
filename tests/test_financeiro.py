"""Testes do núcleo financeiro: financial_math + annual_savings.

Rodar a partir de anti-leon-mcp/:
    .venv/bin/python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engines import annual_savings as savings
from engines import financial_math as fm


class TestConversaoPct(unittest.TestCase):
    def test_pct_para_fracao(self):
        self.assertAlmostEqual(fm.pct_para_fracao(28.0), 0.28)
        self.assertAlmostEqual(fm.pct_para_fracao(0.5), 0.005)
        self.assertAlmostEqual(fm.pct_para_fracao(100.0), 1.0)

    def test_fracao_para_pct(self):
        self.assertAlmostEqual(fm.fracao_para_pct(0.28), 28.0)
        self.assertAlmostEqual(fm.fracao_para_pct(0.005), 0.5)

    def test_ida_e_volta(self):
        for pct in (0.0, 1.5, 13.65, 28.0, 100.0):
            self.assertAlmostEqual(fm.fracao_para_pct(fm.pct_para_fracao(pct)), pct)


class TestIpca(unittest.TestCase):
    def test_acumulacao_eh_produto_nao_soma(self):
        acumulado = fm.acumular_ipca([0.01, 0.02])
        self.assertAlmostEqual(acumulado, 0.0302)
        self.assertNotAlmostEqual(acumulado, 0.01 + 0.02, places=6)

    def test_acumulacao_12_meses_iguais(self):
        acumulado = fm.acumular_ipca([0.005] * 12)
        self.assertAlmostEqual(acumulado, 1.005**12 - 1)
        self.assertGreater(acumulado, 0.005 * 12)  # soma subestima

    def test_vazio_e_deflacao(self):
        self.assertEqual(fm.acumular_ipca([]), 0.0)
        self.assertAlmostEqual(fm.acumular_ipca([0.02, -0.01]), 1.02 * 0.99 - 1)

    def test_corrigir_por_ipca(self):
        self.assertAlmostEqual(fm.corrigir_por_ipca(1000.0, [0.01, 0.02]), 1030.20)


class TestCdi(unittest.TestCase):
    def test_anualizacao_base_252(self):
        diaria = 0.0005
        self.assertAlmostEqual(
            fm.anualizar_cdi_diaria(diaria), (1 + diaria) ** 252 - 1
        )
        # Base 252, não 365: resultado difere do cálculo em dias corridos.
        self.assertNotAlmostEqual(
            fm.anualizar_cdi_diaria(diaria), (1 + diaria) ** 365 - 1, places=4
        )

    def test_ida_e_volta_anual_diaria(self):
        cdi_anual = fm.pct_para_fracao(13.65)
        diaria = fm.cdi_diario_de_anual(cdi_anual)
        self.assertAlmostEqual(fm.anualizar_cdi_diaria(diaria), cdi_anual)

    def test_anualizacao_supera_soma_simples(self):
        self.assertGreater(fm.anualizar_cdi_diaria(0.0005), 0.0005 * 252)


class TestVplTirPaybackRoi(unittest.TestCase):
    def test_vpl(self):
        # -1000 + 600/1.1 + 600/1.1^2 = 41.3223...
        self.assertAlmostEqual(fm.vpl(0.10, [-1000, 600, 600]), 41.3223, places=4)

    def test_vpl_taxa_zero_eh_soma(self):
        self.assertAlmostEqual(fm.vpl(0.0, [-1000, 600, 600]), 200.0)

    def test_tir(self):
        self.assertAlmostEqual(fm.tir([-1000, 1100]), 0.10, places=6)
        tir = fm.tir([-1000, 600, 600])
        self.assertIsNotNone(tir)
        self.assertAlmostEqual(fm.vpl(tir, [-1000, 600, 600]), 0.0, places=6)

    def test_tir_indefinida_retorna_none(self):
        self.assertIsNone(fm.tir([100, 200]))  # sem troca de sinal
        self.assertIsNone(fm.tir([-100, -200]))

    def test_payback_simples_constante(self):
        self.assertAlmostEqual(fm.payback_simples(1200, 300), 4.0)

    def test_payback_simples_interpolado(self):
        self.assertAlmostEqual(fm.payback_simples(1000, [500, 500, 500]), 2.0)
        self.assertAlmostEqual(fm.payback_simples(1200, [500, 500, 500]), 2.4)

    def test_payback_descontado_maior_que_simples(self):
        simples = fm.payback_simples(1000, [600, 600])
        descontado = fm.payback_descontado(1000, [600, 600], 0.10)
        self.assertAlmostEqual(simples, 1 + 400 / 600)
        # 600/1.1 = 545.45; falta 454.55 de 600/1.21 = 495.87
        self.assertAlmostEqual(descontado, 1 + 454.5455 / 495.8678, places=4)
        self.assertGreater(descontado, simples)

    def test_payback_nunca_recupera(self):
        self.assertIsNone(fm.payback_simples(1000, 0))
        self.assertIsNone(fm.payback_simples(1000, [100, 100]))
        self.assertEqual(fm.payback_simples(0, 100), 0.0)

    def test_roi_fracao(self):
        self.assertAlmostEqual(fm.roi(300, 1000), 0.30)
        self.assertAlmostEqual(fm.fracao_para_pct(fm.roi(300, 1000)), 30.0)
        with self.assertRaises(ValueError):
            fm.roi(300, 0)

    def test_taxa_mensal_anual_equivalentes(self):
        mensal = fm.taxa_mensal_de_anual(0.12)
        self.assertAlmostEqual(fm.taxa_anual_de_mensal(mensal), 0.12)
        self.assertNotAlmostEqual(mensal, 0.12 / 12, places=4)


class TestEconomiaAnual(unittest.TestCase):
    def test_economia_mensal_e_anual(self):
        self.assertEqual(savings.economia_mensal(5000, 3500), 1500)
        self.assertEqual(savings.economia_anual(1500), 18000)

    def test_resumo_primeiro_ano_e_acumulada(self):
        resumo = savings.resumo_economia(
            custo_atual_mensal=5000,
            custo_novo_mensal=3500,
            investimento_inicial=6000,
            anos=5,
            margem_liquida=0.10,
        )
        self.assertEqual(resumo["economia_mensal"], 1500)
        self.assertEqual(resumo["economia_anual"], 18000)
        self.assertEqual(resumo["economia_primeiro_ano_liquida"], 12000)
        self.assertEqual(resumo["economia_acumulada"], 18000 * 5 - 6000)
        self.assertEqual(resumo["custo_inercia_anual"], 18000)
        self.assertEqual(resumo["custo_inercia_acumulado"], 90000)
        self.assertEqual(resumo["faturamento_equivalente_anual"], 180000)

    def test_custo_da_inercia_e_faturamento_equivalente(self):
        self.assertEqual(savings.custo_da_inercia(1000, anos=3), 36000)
        self.assertEqual(savings.faturamento_equivalente(12000, 0.10), 120000)
        with self.assertRaises(ValueError):
            savings.faturamento_equivalente(12000, 10)  # 10 não é fração

    def test_acumulada_com_crescimento(self):
        # 12.000 no ano 1 + 13.200 no ano 2 (crescimento de 10%)
        self.assertAlmostEqual(
            savings.economia_acumulada(1000, anos=2, crescimento_anual=0.10),
            25200,
        )


if __name__ == "__main__":
    unittest.main()
