"""Testes do dashboard local (etapa 5): HTML autocontido e Excel.

Rodar a partir de anti-leon-mcp/:
    .venv/bin/python -m unittest tests.test_etapa5_dashboard -v
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engines import dashboard, economic_engine, scenario_engine


def _placar_exemplo():
    # investimento 12.000; fluxo líquido 1.500/mês; 24 meses; sem desconto.
    return economic_engine.placar_do_caixa(
        investimento_inicial=12000,
        economia_mensal=2000,
        custos_recorrentes_mensais=500,
        horizonte_meses=24,
        taxa_desconto_anual=0.0,
    )


class TestDashboardHtml(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def _gerar(self, **kwargs):
        kwargs.setdefault("output_dir", self.tmp)
        resultado = dashboard.gerar_dashboard_html(**kwargs)
        caminho = Path(resultado["caminho"])
        return resultado, caminho, caminho.read_text(encoding="utf-8")

    def test_gera_em_tmp_com_valores_formatados(self):
        resultado, caminho, html_texto = self._gerar(
            titulo="Placar do Caixa — exemplo",
            placar=_placar_exemplo(),
        )
        self.assertTrue(caminho.is_file())
        self.assertEqual(caminho.parent, self.tmp.resolve())
        self.assertEqual(resultado["arquivo"], "dashboard_caixa.html")
        # Formatação R$ pt-BR e demais métricas do placar.
        self.assertIn("R$ 1.500,00", html_texto)    # economia mensal líquida
        self.assertIn("R$ 18.000,00", html_texto)   # economia anual líquida
        self.assertIn("R$ 24.000,00", html_texto)   # acumulado / VPL
        self.assertIn("R$ 12.000,00", html_texto)   # investimento
        self.assertIn("8,0 meses", html_texto)      # payback
        self.assertIn("200,00%", html_texto)        # ROI no horizonte (fração)
        self.assertIn("projeção não é garantia", html_texto)

    def test_sem_recursos_externos(self):
        _, _, html_texto = self._gerar(titulo="Teste", placar=_placar_exemplo())
        minusculo = html_texto.lower()
        self.assertNotIn("http://", minusculo)
        self.assertNotIn("https://", minusculo)
        self.assertNotIn("cdn", minusculo)
        self.assertNotIn("<script", minusculo)
        self.assertNotIn("<link", minusculo)
        self.assertNotIn("src=", minusculo)
        self.assertIn("<style>", minusculo)  # CSS embutido

    def test_escape_de_script_no_titulo_e_nos_textos(self):
        _, _, html_texto = self._gerar(
            titulo="<script>alert(1)</script>",
            placar={"economia_mensal": 1000},
            premissas=["<b>premissa</b> & cia"],
            indicadores=[{"nome": "<i>Selic</i>", "valor": 10.5, "unidade": "%"}],
        )
        self.assertNotIn("<script>alert(1)</script>", html_texto)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_texto)
        self.assertIn("&lt;b&gt;premissa&lt;/b&gt; &amp; cia", html_texto)
        self.assertIn("&lt;i&gt;Selic&lt;/i&gt;", html_texto)

    def test_nome_com_traversal_e_sanitizado(self):
        resultado, caminho, _ = self._gerar(
            titulo="Teste",
            placar={"economia_mensal": 1000},
            nome_arquivo="../fora.html",
        )
        self.assertEqual(resultado["arquivo"], "fora.html")
        self.assertEqual(caminho.parent, self.tmp.resolve())
        self.assertTrue(caminho.is_file())
        self.assertFalse((self.tmp.parent / "fora.html").exists())

        resultado2, caminho2, _ = self._gerar(
            titulo="Teste",
            placar={"economia_mensal": 1000},
            nome_arquivo="../../etc/passwd",
        )
        self.assertEqual(resultado2["arquivo"], "passwd.html")
        self.assertEqual(caminho2.parent, self.tmp.resolve())

    def test_chaves_ausentes_omitidas_e_cenarios_indicadores_premissas(self):
        cenarios = scenario_engine.gerar_cenarios(
            {
                "investimento_inicial": 12000,
                "economia_mensal": 2000,
                "custos_recorrentes_mensais": 500,
                "horizonte_meses": 24,
            }
        )
        _, _, html_texto = self._gerar(
            titulo="Com cenários",
            placar={"economia_mensal": 1500, "economia_anual": 18000},
            cenarios=cenarios,
            indicadores=[
                {"nome": "Selic meta", "valor": 0.105, "formato": "percentual"},
                {"nome": "IPCA 12m", "valor": 4.5, "unidade": "%"},
            ],
            premissas=["Economia mensal constante."],
        )
        self.assertIn("R$ 1.500,00", html_texto)
        self.assertNotIn("VPL</div>", html_texto)  # sem cartão de VPL no placar
        for nome in ("base", "otimista", "pessimista"):
            self.assertIn(nome, html_texto)
        self.assertIn("Selic meta", html_texto)
        self.assertIn("10,50%", html_texto)
        self.assertIn("Economia mensal constante.", html_texto)

    def test_resumo_annual_savings_cinco_anos(self):
        from engines import annual_savings

        resumo = annual_savings.resumo_economia(
            custo_atual_mensal=3000,
            custo_novo_mensal=2000,
            investimento_inicial=6000,
            anos=5,
        )
        _, _, html_texto = self._gerar(titulo="Resumo", placar=resumo)
        self.assertIn("Economia acumulada (5 anos)", html_texto)
        self.assertIn("R$ 54.000,00", html_texto)  # 1.000 x 60 - 6.000


class TestDashboardExcel(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_excel_abas_valores_sem_formulas(self):
        from openpyxl import load_workbook

        cenarios = scenario_engine.gerar_cenarios(
            {
                "investimento_inicial": 12000,
                "economia_mensal": 2000,
                "custos_recorrentes_mensais": 500,
                "horizonte_meses": 24,
            }
        )
        resultado = dashboard.gerar_dashboard_excel(
            titulo="Placar do Caixa — exemplo",
            placar=_placar_exemplo(),
            cenarios=cenarios,
            premissas=["Economia mensal constante."],
            output_dir=self.tmp,
        )
        caminho = Path(resultado["caminho"])
        self.assertTrue(caminho.is_file())
        self.assertEqual(resultado["arquivo"], "dashboard_caixa.xlsx")

        wb = load_workbook(caminho)
        self.assertEqual(wb.sheetnames, ["Placar", "Cenários", "Premissas"])

        valores_placar = [c.value for row in wb["Placar"].iter_rows() for c in row]
        self.assertIn(1500, valores_placar)    # fluxo mensal líquido (valor)
        self.assertIn(24000, valores_placar)   # VPL/acumulado (valor)
        self.assertIn(2.0, valores_placar)     # ROI fração, sem converter

        textos_cenarios = [c.value for row in wb["Cenários"].iter_rows() for c in row]
        for nome in ("base", "otimista", "pessimista"):
            self.assertIn(nome, textos_cenarios)

        textos_premissas = [
            c.value for row in wb["Premissas"].iter_rows() for c in row
        ]
        self.assertIn("Economia mensal constante.", textos_premissas)
        self.assertTrue(
            any(
                isinstance(v, str) and "projeção não é garantia" in v
                for v in textos_premissas
            )
        )

        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for celula in row:
                    self.assertNotEqual(celula.data_type, "f")  # nenhuma fórmula

    def test_excel_nome_sanitizado_e_texto_nao_vira_formula(self):
        from openpyxl import load_workbook

        resultado = dashboard.gerar_dashboard_excel(
            titulo="=SOMA(A1:A2)",
            placar={"economia_mensal": 1000},
            nome_arquivo="../fora.xlsx",
            output_dir=self.tmp,
        )
        caminho = Path(resultado["caminho"])
        self.assertEqual(resultado["arquivo"], "fora.xlsx")
        self.assertEqual(caminho.parent, self.tmp.resolve())
        wb = load_workbook(caminho)
        self.assertNotEqual(wb["Placar"]["A1"].data_type, "f")


if __name__ == "__main__":
    unittest.main()
