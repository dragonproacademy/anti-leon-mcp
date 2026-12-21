"""Testes da etapa 5: busca semântica TF-IDF e OCR gracioso.

Fixtures 100% sintéticas criadas em diretório temporário (3 documentos
Markdown de temas distintos); nenhum teste toca a knowledge_base/ real
nem instala nada. O caminho indisponível do OCR é forçado com mock,
funcione ou não o Tesseract no ambiente.
Rodar: .venv/bin/python -m unittest tests.test_etapa5_knowledge -v
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from knowledge import build_index, pesquisar_semantico, status_ocr  # noqa: E402
from knowledge.ocr import extrair_texto_ocr_pdf  # noqa: E402

METODO_ESPERADO = (
    "tf-idf-cosseno (similaridade lexical ponderada, não embedding neural)"
)

DOC_HOLDING = """---
titulo: Holding Familiar Sintética
autor: Autora Sintética de Teste
ano: 2099
---

# Holding Familiar Sintética

## Sucessão e governança

<!-- página 7 -->

A holding familiar organiza o patrimônio da família e prepara a
sucessão dos herdeiros com governança, acordo de sócios e regras
claras de administração dos bens.

Sem planejamento, o inventário judicial trava o patrimônio, expõe os
herdeiros a conflitos e consome liquidez com custas sobre a
transmissão dos bens aos herdeiros.

A governança da holding define quem administra imóveis,
participações e investimentos, protegendo o patrimônio contra
disputas entre herdeiros e sócios.
"""

DOC_REFORMA = """---
titulo: Reforma Tributária Sintética
autor: Autor Sintético de Teste
ano: 2098
---

# Reforma Tributária Sintética

## IBS e CBS

O IBS e a CBS substituem tributos sobre o consumo com alíquota
uniforme, crédito amplo para o contribuinte e não cumulatividade
plena ao longo da cadeia produtiva.

A transição da reforma tributária exige adaptação de sistemas,
revisão de contratos e atenção ao crédito acumulado pelo
contribuinte durante a mudança de regime.
"""

DOC_CULINARIA = """# Receitas Sintéticas de Bolo

## Bolo de cenoura

Bata a cenoura com ovos, óleo e açúcar, misture a farinha de trigo
e o fermento, e asse em forno preaquecido até dourar a cobertura
de chocolate.

O bolo de fubá leva milho, leite, queijo ralado e erva-doce, e
combina com café passado na hora em tarde de chuva.
"""


class Etapa5TestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        raiz = Path(self._tmp.name)
        self.base = raiz / "knowledge_base"
        self.base.mkdir(parents=True)
        (self.base / "holding.md").write_text(DOC_HOLDING, encoding="utf-8")
        (self.base / "reforma.md").write_text(DOC_REFORMA, encoding="utf-8")
        (self.base / "culinaria.md").write_text(
            DOC_CULINARIA, encoding="utf-8"
        )
        self.index_path = raiz / "cache" / "library.sqlite3"

    def pesquisar(self, consulta, **kwargs):
        return pesquisar_semantico(
            consulta, base_dir=self.base, index_path=self.index_path,
            **kwargs
        )


class TestBuscaSemantica(Etapa5TestCase):
    def test_tema_certo_no_topo_sem_frase_exata(self):
        build_index(self.base, self.index_path)
        # Termos espalhados pelo documento, sem nenhuma frase exata e
        # com termos ausentes ("proteger"/"organizar") — a busca AND de
        # search_library não acharia; o TF-IDF/cosseno acha pelo tema.
        resultados = self.pesquisar(
            "como proteger o patrimônio e organizar a sucessão "
            "dos herdeiros sem inventário"
        )
        self.assertTrue(resultados)
        topo = resultados[0]
        self.assertEqual(topo["arquivo"], "holding.md")
        self.assertEqual(topo["autor"], "Autora Sintética de Teste")
        self.assertEqual(topo["titulo"], "Holding Familiar Sintética")
        self.assertIn("patrimônio", topo["trecho"])  # trecho ORIGINAL
        self.assertIn("holding.md", topo["citacao"])
        self.assertEqual(topo["metodo"], METODO_ESPERADO)
        self.assertGreater(topo["score_semantico"], 0)
        self.assertLessEqual(topo["score_semantico"], 1)
        self.assertEqual(topo["score"], topo["score_semantico"])
        scores = [r["score_semantico"] for r in resultados]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_outro_tema_tambem_vence_no_seu_assunto(self):
        build_index(self.base, self.index_path)
        resultados = self.pesquisar(
            "alíquota do imposto sobre consumo e crédito do contribuinte"
        )
        self.assertTrue(resultados)
        self.assertEqual(resultados[0]["arquivo"], "reforma.md")

    def test_sem_acentos_na_consulta(self):
        build_index(self.base, self.index_path)
        com = self.pesquisar("patrimônio sucessão herdeiros")
        sem = self.pesquisar("patrimonio sucessao herdeiros")
        self.assertTrue(com)
        self.assertEqual(
            [(r["arquivo"], r["pagina"]) for r in com],
            [(r["arquivo"], r["pagina"]) for r in sem],
        )

    def test_pagina_e_localizacao_preservadas(self):
        build_index(self.base, self.index_path)
        resultados = self.pesquisar("patrimônio herdeiros governança")
        self.assertTrue(resultados)
        self.assertEqual(resultados[0]["pagina"], 7)
        self.assertEqual(resultados[0]["pagina_tipo"], "marcador")

    def test_limite_respeitado(self):
        build_index(self.base, self.index_path)
        resultados = self.pesquisar("patrimônio herdeiros", limite=1)
        self.assertEqual(len(resultados), 1)

    def test_consulta_vazia_stopwords_e_sem_match(self):
        build_index(self.base, self.index_path)
        self.assertEqual(self.pesquisar(""), [])
        self.assertEqual(self.pesquisar("   "), [])
        self.assertEqual(self.pesquisar("de a o que se para com"), [])
        self.assertEqual(self.pesquisar("xilofone marciano inexistente"), [])

    def test_fallback_sem_indice_extrai_direto(self):
        # Sem índice e sem atualizar: extração direta, sem criar índice.
        resultados = self.pesquisar(
            "patrimônio sucessão herdeiros governança",
            atualizar_indice=False,
        )
        self.assertTrue(resultados)
        self.assertEqual(resultados[0]["arquivo"], "holding.md")
        self.assertFalse(self.index_path.exists())

    def test_base_inexistente_gracioso(self):
        resultados = pesquisar_semantico(
            "holding patrimônio",
            base_dir=Path(self._tmp.name) / "nao-existe",
            index_path=Path(self._tmp.name) / "sem-indice.sqlite3",
            atualizar_indice=False,
        )
        self.assertEqual(resultados, [])

    def test_metadado_ausente_nao_inventado(self):
        build_index(self.base, self.index_path)
        resultados = self.pesquisar("bolo de cenoura com cobertura")
        self.assertTrue(resultados)
        topo = resultados[0]
        self.assertEqual(topo["arquivo"], "culinaria.md")
        self.assertIsNone(topo["autor"])
        self.assertIsNone(topo["ano"])
        self.assertIn("AUTOR NÃO IDENTIFICADO", topo["citacao"])


class TestOcr(Etapa5TestCase):
    def test_status_ocr_formato(self):
        status = status_ocr()
        self.assertIsInstance(status["disponivel"], bool)
        self.assertIsInstance(status["componentes"], dict)
        for chave in (
            "tesseract_binario", "tesseract_disponivel", "pytesseract",
            "pdf2image", "pillow", "renderizacao_pdf",
        ):
            self.assertIn(chave, status["componentes"])
        self.assertIsInstance(status["faltando"], list)
        instrucao = status["instrucao_instalacao"]
        self.assertTrue(instrucao)
        self.assertIn("pip install pytesseract", instrucao)
        self.assertTrue(
            any(gestor in instrucao for gestor in ("apt", "brew", "winget"))
        )
        # disponivel coerente com a lista do que falta.
        self.assertEqual(status["disponivel"], not status["faltando"])

    def test_status_ocr_tudo_ausente_via_mock(self):
        with patch("knowledge.ocr.shutil.which", return_value=None), \
                patch("knowledge.ocr._modulo_disponivel",
                      return_value=False):
            status = status_ocr()
        self.assertFalse(status["disponivel"])
        self.assertEqual(len(status["faltando"]), 3)
        self.assertIn("tesseract", status["instrucao_instalacao"].lower())

    def test_extrair_indisponivel_nao_levanta_e_preserva_original(self):
        pdf = Path(self._tmp.name) / "escaneado.pdf"
        conteudo = b"%PDF-1.4 conteudo sintetico nao e um pdf de verdade"
        pdf.write_bytes(conteudo)
        status_falso = {
            "disponivel": False,
            "componentes": {
                "tesseract_disponivel": False,
                "pytesseract": False,
                "renderizacao_pdf": False,
            },
            "faltando": ["binário tesseract", "pacote Python pytesseract"],
            "instrucao_instalacao": "instale assim (instrução sintética)",
        }
        with patch("knowledge.ocr.status_ocr", return_value=status_falso):
            resultado = extrair_texto_ocr_pdf(pdf)
        self.assertFalse(resultado["disponivel"])
        self.assertFalse(resultado["sucesso"])
        self.assertTrue(resultado["erro"])
        self.assertIn("instrução sintética",
                      resultado["instrucao_instalacao"])
        self.assertEqual(resultado["texto"], "")
        self.assertEqual(pdf.read_bytes(), conteudo)  # original intacto

    def test_extrair_sem_renderizacao_explica(self):
        pdf = Path(self._tmp.name) / "escaneado.pdf"
        pdf.write_bytes(b"%PDF-1.4 sintetico")
        status_falso = {
            "disponivel": False,
            "componentes": {
                "tesseract_disponivel": True,
                "pytesseract": True,
                "renderizacao_pdf": False,
            },
            "faltando": ["renderização de PDF"],
            "instrucao_instalacao": "instale pdf2image/poppler ou PyMuPDF",
        }
        with patch("knowledge.ocr.status_ocr", return_value=status_falso):
            resultado = extrair_texto_ocr_pdf(pdf, idioma="por")
        self.assertFalse(resultado["disponivel"])
        self.assertFalse(resultado["sucesso"])
        self.assertIn("renderização", resultado["erro"])

    def test_extrair_arquivo_inexistente_gracioso(self):
        resultado = extrair_texto_ocr_pdf(
            Path(self._tmp.name) / "nao-existe.pdf"
        )
        self.assertFalse(resultado["sucesso"])
        self.assertIn("não encontrado", resultado["erro"])


if __name__ == "__main__":
    unittest.main()
