"""Testes do pacote knowledge/ com fixtures 100% sintéticas.

Nenhum teste toca a knowledge_base/ real: a biblioteca sintética é
montada em diretório temporário (fixtures textuais versionadas +
binários PDF/DOCX/XLSX gerados em runtime, TEST-001) e o índice fica
dentro dele. Clone limpo, sem binário no repositório, passa.
Rodar: .venv/bin/python -m unittest tests.test_knowledge -v
"""

from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from knowledge import (  # noqa: E402
    build_index,
    catalog,
    format_citations,
    integrity_report,
    search_library,
)
from knowledge.citations import partial_reference  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sinteticas import montar_biblioteca_sintetica  # noqa: E402


def _hashes(base: Path) -> dict[str, str]:
    return {
        p.relative_to(base).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(base.rglob("*")) if p.is_file() and not p.is_symlink()
    }


class KnowledgeTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        raiz = Path(self._tmp.name)
        self.base = montar_biblioteca_sintetica(raiz / "knowledge_base")
        self.index_path = raiz / "cache" / "knowledge_index" / "library.sqlite3"

    def buscar(self, termo, **kwargs):
        return search_library(
            termo, base_dir=self.base, index_path=self.index_path, **kwargs
        )

    def indexar(self, **kwargs):
        return build_index(self.base, self.index_path, **kwargs)


class TestBusca(KnowledgeTestCase):
    def test_busca_sem_acento_encontra_com_acento(self):
        resultados = self.buscar("elisao")
        self.assertTrue(resultados)
        trechos = " ".join(r["trecho"] for r in resultados)
        self.assertIn("elisão", trechos)  # trecho é o texto ORIGINAL

    def test_busca_com_acento_tambem_encontra(self):
        sem = self.buscar("elisao fiscal")
        com = self.buscar("elisão fiscal")
        self.assertTrue(sem)
        self.assertEqual(
            [(r["arquivo"], r["pagina"]) for r in sem],
            [(r["arquivo"], r["pagina"]) for r in com],
        )

    def test_frase_exata_entre_aspas(self):
        resultados = self.buscar('"elisão fiscal lícita"')
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["arquivo"], "livro-sintetico.md")
        self.assertEqual(resultados[0]["pagina"], 12)
        # Mesmas palavras fora de ordem não casam a frase exata.
        self.assertEqual(self.buscar('"lícita fiscal elisão"'), [])

    def test_multiplos_termos_todos_obrigatorios(self):
        resultados = self.buscar("holding sucessão")
        self.assertTrue(resultados)
        self.assertTrue(all("holding" in r["trecho"].lower()
                            or "sucessão" in r["trecho"].lower()
                            for r in resultados))
        self.assertEqual(self.buscar("holding termoquenaoexiste"), [])

    def test_subpasta_recursiva(self):
        resultados = self.buscar("crédito presumido")
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["arquivo"], "subpasta/nota.txt")
        self.assertEqual(resultados[0]["pagina"], 3)
        self.assertEqual(resultados[0]["pagina_tipo"], "marcador")

    def test_marcador_pagina_12_e_secao(self):
        resultados = self.buscar('"substância econômica"')
        self.assertEqual(len(resultados), 1)
        r = resultados[0]
        self.assertEqual(r["pagina"], 12)
        self.assertEqual(r["pagina_tipo"], "marcador")
        self.assertIn("Capítulo 1", r["secao"])
        self.assertIn("p. 12 (marcador de página do arquivo)", r["citacao"])

    def test_ranking_relevancia(self):
        resultados = self.buscar("elisão")
        # O trecho que repete "elisão" várias vezes vem antes do que cita uma vez.
        posicoes = [r["arquivo"] for r in resultados]
        self.assertEqual(posicoes[0], "livro-sintetico.md")
        scores = [r["score"] for r in resultados]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_filtro_extensao_e_documento(self):
        so_pdf = self.buscar("elisao", extensoes=["pdf"])
        self.assertTrue(so_pdf)
        self.assertTrue(all(r["extensao"] == ".pdf" for r in so_pdf))
        so_livro = self.buscar("elisão", documento="livro-sintetico")
        self.assertTrue(so_livro)
        self.assertTrue(all(r["arquivo"] == "livro-sintetico.md" for r in so_livro))

    def test_consulta_vazia(self):
        self.assertEqual(self.buscar(""), [])
        self.assertEqual(self.buscar("   "), [])


class TestFormatos(KnowledgeTestCase):
    def test_pdf_com_texto_pagina_fisica(self):
        resultados = self.buscar("sintetica em PDF")
        self.assertEqual(len(resultados), 1)
        r = resultados[0]
        self.assertEqual(r["arquivo"], "com-texto.pdf")
        self.assertEqual(r["pagina"], 1)
        self.assertEqual(r["pagina_tipo"], "fisica_pdf")
        self.assertIn("p. física 1 do PDF", r["citacao"])

    def test_pdf_sem_texto_e_invalido(self):
        stats = self.indexar()
        self.assertIn("sem-texto.pdf", stats["sem_texto"])
        self.assertIn("vazio.md", stats["sem_texto"])
        falhas = {f["arquivo"] for f in stats["falhas"]}
        self.assertIn("invalido.pdf", falhas)
        # Busca continua funcionando apesar do PDF inválido.
        self.assertTrue(self.buscar("elisão"))

    def test_docx_paragrafo_tabela_e_sem_pagina(self):
        resultados = self.buscar("compensação tributária")
        self.assertEqual(len(resultados), 1)
        r = resultados[0]
        self.assertEqual(r["arquivo"], "parecer-sintetico.docx")
        self.assertIsNone(r["pagina"])  # página nunca inventada
        self.assertIn("Análise", r["secao"])
        self.assertEqual(r["autor"], "Autor Sintético DOCX")
        tabela = self.buscar("CBS sintética")
        self.assertTrue(any("tabela" in (t["localizacao"] or "")
                            for t in tabela))

    def test_xlsx_multi_aba_formula_e_celula(self):
        resultados = self.buscar("alíquota sintética de IBS")
        self.assertEqual(len(resultados), 1)
        r = resultados[0]
        self.assertEqual(r["arquivo"], "simulador-sintetico.xlsx")
        self.assertEqual(r["secao"], "Detalhes")
        self.assertIn("aba 'Detalhes'", r["localizacao"])
        formula = self.buscar("imposto sintético")
        self.assertTrue(formula)
        trecho = " ".join(f["trecho"] for f in formula)
        self.assertIn("=B1*0.1", trecho)          # fórmula distinguida
        self.assertIn("sem valor em cache", trecho)  # valor não inventado

    def test_csv_cabecalho_linha_coluna(self):
        resultados = self.buscar("lucro presumido")
        self.assertEqual(len(resultados), 1)
        r = resultados[0]
        self.assertEqual(r["arquivo"], "dados.csv")
        self.assertIn("regime: Lucro Presumido", r["trecho"])
        self.assertIn("linha 3", r["localizacao"])
        self.assertIn("alíquota", r["localizacao"])


class TestIndice(KnowledgeTestCase):
    def test_incremental_nao_reprocessa_inalterado(self):
        primeira = self.indexar()
        self.assertGreater(primeira["indexados"], 0)
        segunda = self.indexar()
        self.assertEqual(segunda["indexados"], 0)
        self.assertEqual(segunda["reutilizados"], primeira["total"])

    def test_incremental_reprocessa_so_o_alterado(self):
        self.indexar()
        alvo = self.base / "sem-metadados.md"
        alvo.write_text(
            alvo.read_text(encoding="utf-8") + "\nNovo parágrafo sintético.\n",
            encoding="utf-8",
        )
        stats = self.indexar()
        self.assertEqual(stats["indexados"], 1)
        self.assertTrue(self.buscar("novo parágrafo sintético"))

    def test_reconstruir_indice(self):
        self.indexar()
        stats = self.indexar(rebuild=True)
        self.assertEqual(stats["indexados"], stats["total"])
        self.assertEqual(stats["reutilizados"], 0)
        self.assertTrue(self.buscar("elisão"))

    def test_biblioteca_vazia(self):
        vazia = Path(self._tmp.name) / "vazia"
        vazia.mkdir()
        indice = Path(self._tmp.name) / "vazia.sqlite3"
        stats = build_index(vazia, indice)
        self.assertEqual(stats["total"], 0)
        self.assertEqual(
            search_library("elisão", base_dir=vazia, index_path=indice), []
        )
        cat = catalog(vazia, indice)
        self.assertEqual(cat["total_arquivos"], 0)
        self.assertEqual(cat["pesquisaveis"], 0)

    def test_fallback_sem_fts5_simulado(self):
        stats = self.indexar(usar_fts5=False)
        self.assertFalse(stats["fts5"])
        resultados = search_library(
            '"elisão fiscal lícita"', base_dir=self.base,
            index_path=self.index_path, atualizar_indice=False,
        )
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["pagina"], 12)
        self.assertTrue(search_library(
            "elisao", base_dir=self.base, index_path=self.index_path,
            atualizar_indice=False,
        ))

    def test_busca_sem_indice_previo_textual(self):
        # Sem índice e sem atualizar: busca textual direta nos arquivos.
        resultados = search_library(
            "elisão", base_dir=self.base, index_path=self.index_path,
            atualizar_indice=False,
        )
        self.assertTrue(resultados)
        self.assertFalse(self.index_path.exists())

    def test_checksum_original_preservado(self):
        antes = _hashes(self.base)
        self.indexar()
        self.buscar("elisão")
        catalog(self.base, self.index_path)
        inventario = Path(self._tmp.name) / "inventario.sha256"
        inventario.write_text(
            "".join(f"{h}  knowledge_base/{rel}\n"
                    for rel, h in sorted(antes.items())),
            encoding="utf-8",
        )
        integrity_report(self.base, inventario)
        self.assertEqual(_hashes(self.base), antes)


class TestCatalogoEIntegridade(KnowledgeTestCase):
    def test_catalogo_contagens_e_duplicidade_sem_exclusao(self):
        cat = catalog(self.base, self.index_path)
        self.assertEqual(cat["por_extensao"][".md"], 5)
        self.assertEqual(cat["por_extensao"][".pdf"], 3)
        self.assertIn("sem-texto.pdf", cat["sem_texto"])
        self.assertIn("invalido.pdf", {f["arquivo"] for f in cat["falhas"]})
        self.assertGreater(cat["pesquisaveis"], 0)
        duplicidades = cat["duplicidades_candidatas"]
        self.assertEqual(len(duplicidades), 1)
        self.assertEqual(
            duplicidades[0]["arquivos"], ["duplicado-a.md", "duplicado-b.md"]
        )
        # Detectar duplicidade nunca apaga nada.
        self.assertTrue((self.base / "duplicado-a.md").is_file())
        self.assertTrue((self.base / "duplicado-b.md").is_file())

    def test_integridade_novos_ausentes_alterados(self):
        hashes = _hashes(self.base)
        inventario = Path(self._tmp.name) / "inventario.sha256"
        inventario.write_text(
            "".join(f"{h}  knowledge_base/{rel}\n"
                    for rel, h in sorted(hashes.items())),
            encoding="utf-8",
        )
        limpo = integrity_report(self.base, inventario)
        self.assertTrue(limpo["integro"])
        self.assertEqual(limpo["novos"], [])

        (self.base / "novo.md").write_text("# Novo\n", encoding="utf-8")
        (self.base / "sem-metadados.md").write_text("# Alterado\n", encoding="utf-8")
        (self.base / "dados.csv").unlink()
        relatorio = integrity_report(self.base, inventario)
        self.assertFalse(relatorio["integro"])
        self.assertEqual(relatorio["novos"], ["novo.md"])
        self.assertEqual(relatorio["ausentes"], ["dados.csv"])
        self.assertEqual(
            [a["arquivo"] for a in relatorio["alterados"]], ["sem-metadados.md"]
        )
        # Nada foi apagado/restaurado pelo relatório.
        self.assertTrue((self.base / "novo.md").is_file())
        self.assertEqual(
            (self.base / "sem-metadados.md").read_text(encoding="utf-8"),
            "# Alterado\n",
        )

    def test_symlink_que_escapa_da_base_nao_e_seguido(self):
        fora = Path(self._tmp.name) / "fora.md"
        fora.write_text("# Fora\n\nsegredosintetico fora da base.\n",
                        encoding="utf-8")
        try:
            (self.base / "atalho.md").symlink_to(fora)
        except (OSError, NotImplementedError):
            self.skipTest("symlink não suportado neste ambiente")
        self.assertEqual(self.buscar("segredosintetico"), [])
        cat = catalog(self.base, self.index_path)
        self.assertIn("atalho.md", {i["arquivo"] for i in cat["ignorados"]})


class TestCitacoes(KnowledgeTestCase):
    def test_citacao_sem_metadado_inventado(self):
        resultados = self.buscar("elisão", documento="sem-metadados")
        self.assertTrue(resultados)
        citacao = resultados[0]["citacao"]
        self.assertIn("AUTOR NÃO IDENTIFICADO", citacao)
        self.assertIn("sem-metadados.md", citacao)
        self.assertIsNone(resultados[0]["autor"])
        self.assertIsNone(resultados[0]["ano"])

    def test_citacao_com_metadados_do_frontmatter(self):
        resultados = self.buscar('"elisão fiscal lícita"')
        citacao = format_citations(resultados)[0]
        self.assertIn("Autora Sintética de Teste", citacao)
        self.assertIn("Planejamento Tributário Sintético", citacao)
        self.assertIn("livro-sintetico.md", citacao)

    def test_referencia_parcial_sem_inventar_abnt(self):
        cat = catalog(self.base, self.index_path)
        docs = {d["arquivo"]: d for d in cat["documentos"]}
        ref_livro = partial_reference(docs["livro-sintetico.md"])
        self.assertIn("Autora Sintética de Teste", ref_livro)
        self.assertIn("Editora Fictícia", ref_livro)
        self.assertIn("2099", ref_livro)
        self.assertIn("referência parcial", ref_livro)
        ref_sem = partial_reference(docs["sem-metadados.md"])
        self.assertIn("AUTOR NÃO IDENTIFICADO", ref_sem)
        self.assertIn("ANO NÃO IDENTIFICADO", ref_sem)
        self.assertIn("EDITORA NÃO IDENTIFICADA", ref_sem)


if __name__ == "__main__":
    unittest.main()
