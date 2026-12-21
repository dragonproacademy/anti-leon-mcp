import asyncio, inspect, unittest
import server

class TestLegadas(unittest.TestCase):
    def test_assinaturas(self):
        self.assertEqual(list(inspect.signature(server.consultar_biblioteca_privada).parameters), ["termo","limite"])
        self.assertIn("aliquota_iva_dual_pct", inspect.signature(server.simular_reforma_tributaria).parameters)
        for nome in ["consultar_legislacao_oficial","radar_noticias_reuters","simular_reforma_tributaria","gerar_planilha_simulador_excel","consultar_biblioteca_privada","gerar_documento_word","consultar_indicadores_bcb","anti_leon_persona"]:
            self.assertTrue(callable(getattr(server, nome)), nome)
    def test_simulador_pct_e_premissas(self):
        r = server.simular_reforma_tributaria(100000, 40000, 25000)
        self.assertAlmostEqual(r["imposto_ibs_cbs_liquido_mensal"], 16800.0)
        self.assertIn("premissas_e_simplificacoes", r)
        # folha maior não muda imposto (sem crédito)
        r2 = server.simular_reforma_tributaria(100000, 40000, 90000)
        self.assertEqual(r["imposto_ibs_cbs_liquido_mensal"], r2["imposto_ibs_cbs_liquido_mensal"])
    def test_persona_leao(self):
        self.assertIn("LEÃO", server.anti_leon_persona())
    def test_novas_tools_economicas_fracao(self):
        r = server.calcular_economia_anual(10000, 8000, 6000, 5)
        self.assertEqual(r["economia_anual"], 24000)
        p = server.placar_do_caixa(24000, 15000, 3000, 60, 0.10)
        self.assertTrue(p)
        c = server.custo_da_inercia(12000, 1, 0.12)
        self.assertAlmostEqual(c["faturamento_equivalente_anual"], 1200000.0)
if __name__ == "__main__":
    unittest.main()
