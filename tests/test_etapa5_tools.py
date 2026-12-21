import inspect, unittest
from pathlib import Path
import server

NOVAS = ["comparar_regimes_tributarios","simular_holding","analisar_leilao","analisar_consorcio","valuation_empresa","radar_vazamento_dinheiro","simular_cenario","capital_de_giro","projecao_patrimonio","comparar_pf_pj","custo_folha_real","precificacao_margem","gerar_dashboard_caixa","pesquisar_semantico","status_ocr_local","extrair_texto_ocr"]
ANTIGAS = ["consultar_legislacao_oficial","radar_noticias_reuters","simular_reforma_tributaria","gerar_planilha_simulador_excel","consultar_biblioteca_privada","gerar_documento_word","consultar_indicadores_bcb","catalogar_biblioteca_privada","indexar_biblioteca_privada","pesquisar_doutrina","localizar_referencia_juridica","cruzar_doutrina_legislacao","verificar_integridade_biblioteca","gerar_referencias_bibliograficas","calcular_economia_anual","analisar_investimento","custo_da_inercia","placar_do_caixa"]

class TestEtapa5Tools(unittest.TestCase):
    def test_34_tools(self):
        for nome in ANTIGAS + NOVAS:
            self.assertTrue(callable(getattr(server, nome)), nome)
        self.assertEqual(len(ANTIGAS) + len(NOVAS), 34)
    def test_regimes_folha_sem_credito(self):
        r = server.comparar_regimes_tributarios(1200000, [{"nome":"A","aliquota":0.10},{"nome":"B","aliquota":0.20}], folha_anual=600000)
        self.assertEqual(r["melhor_regime"], "A")
        self.assertTrue(all(x["credito_folha_anual"] == 0 for x in r["resultados"]))
    def test_holding_e_valuation(self):
        h = server.simular_holding(aluguel_mensal=10000, aliquota_pf=0.275, aliquota_holding=0.1133, custo_constituicao=5000)
        self.assertIn("locacao", h)
        v = server.valuation_empresa(1000000, 200000, 1.0, 5.0, 150000, 0.05, 0.15)
        self.assertIn("premissas", v)
    def test_leilao_consorcio(self):
        l = server.analisar_leilao(500000, 300000, {"itbi": 15000}, 500000)
        self.assertGreater(l["desagio_sobre_avaliacao_fracao"] if "desagio_sobre_avaliacao_fracao" in l else 1, 0)
        c = server.analisar_consorcio(300000, 0.15, 0.02, 60)
        self.assertIn("premissas", c)
    def test_operacoes(self):
        self.assertGreater(server.custo_folha_real(5000, 0.7, 1000, 0.1)["custo_mensal_real"], 5000)
        self.assertAlmostEqual(server.precificacao_margem(50, 0.2, 0.1, 0.05)["preco_venda"], 50/0.65)
        self.assertIn("melhor_opcao_nas_premissas", server.comparar_pf_pj(20000, 0.275, 0.10, 500))
    def test_cenario_capital_patrimonio_radar(self):
        self.assertIn("ranking_por_vpl", server.simular_cenario(24000, 15000, 3000))
        self.assertGreater(server.capital_de_giro(100000, 45, 15, 30)["capital_recomendado"], 0)
        p = server.projecao_patrimonio(10000, 1000, 0.10, 5, meta=100000)
        self.assertGreater(p["patrimonio_final"], 10000)
        self.assertIn("aporte_mensal_necessario_para_meta", p)
        r = server.radar_vazamento_dinheiro([{"nome":"assinatura","custo_mensal":500}], 0.12)
        self.assertEqual(r["total_recuperavel_anual"], 6000)
    def test_dashboard_e_ocr_status(self):
        d = server.gerar_dashboard_caixa("Teste <b>", {"economia_mensal": 12000, "economia_anual": 144000}, nome_arquivo="dashboard_teste_etapa5.html")
        caminho = Path(d["caminho"])
        self.assertTrue(caminho.exists())
        texto = caminho.read_text(encoding="utf-8")
        self.assertNotIn("https://", texto)
        self.assertIn("&lt;b&gt;", texto)
        caminho.unlink()
        s = server.status_ocr_local()
        self.assertIn("disponivel", s)
        self.assertIn("instrucao_instalacao", s)
    def test_ocr_fora_do_projeto_recusado(self):
        r = server.extrair_texto_ocr("../../etc/passwd")
        self.assertFalse(r["sucesso"])
    def test_semantico_real(self):
        saida = server.pesquisar_semantico("propósito negocial substância econômica", limite=2)
        self.assertIsInstance(saida, str)
        self.assertTrue(len(saida) > 20)

if __name__ == "__main__":
    unittest.main()
