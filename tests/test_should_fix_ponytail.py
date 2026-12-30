"""Regressões dos Should fix 7-13 da auditoria ponytail-audit.

Um teste curto por achado, só o caso concreto do relatório.
"""

from __future__ import annotations

import json
import os
import sys
import types
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from knowledge import build_index, search_library
from knowledge.extractors import extract_file
from knowledge.indexer import connect_index


def _base(tmp_path: Path) -> tuple[Path, Path]:
    base = tmp_path / "knowledge_base"
    base.mkdir()
    return base, tmp_path / "indice.sqlite3"


def test_7_extrator_recusa_zip_bomb_e_arquivo_acima_do_teto(tmp_path, monkeypatch):
    import knowledge.extractors as extractors

    base, _ = _base(tmp_path)
    bomba = base / "bomba.docx"
    with zipfile.ZipFile(bomba, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", "0" * 5000)
    monkeypatch.setattr(extractors, "MAX_DESCOMPACTADO_BYTES", 1024)
    doc = extract_file(bomba, base)
    assert doc.status == "erro"
    assert "zip bomb" in (doc.erro or "")

    grande = base / "grande.md"
    grande.write_text("x" * 5000, encoding="utf-8")
    monkeypatch.setattr(extractors, "MAX_ARQUIVO_BYTES", 1024)
    doc = extract_file(grande, base)
    assert doc.status == "erro"
    assert "teto de extração" in (doc.erro or "")


def test_8_ocr_para_no_teto_de_paginas_com_prazo(tmp_path, monkeypatch):
    from knowledge.ocr import MAX_PAGINAS_OCR, _ocr_paginas

    prazos = []

    class _Pagina:
        def get_pixmap(self, dpi):
            assert dpi == 300
            return types.SimpleNamespace(
                save=lambda caminho: Path(caminho).write_bytes(b"png")
            )

    class _Doc:
        def __len__(self):
            return MAX_PAGINAS_OCR + 10

        def __getitem__(self, indice):
            return _Pagina()

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    monkeypatch.setitem(
        sys.modules, "fitz",
        types.SimpleNamespace(open=lambda caminho: _Doc()),
    )
    falso = types.SimpleNamespace(
        image_to_string=lambda caminho, lang, timeout: (
            prazos.append(timeout) or "texto"
        )
    )
    paginas, total = _ocr_paginas(
        tmp_path / "x.pdf", {"pymupdf": True}, falso, "por"
    )
    assert total == MAX_PAGINAS_OCR + 10
    assert len(paginas) == MAX_PAGINAS_OCR
    assert prazos and all(p > 0 for p in prazos)


def test_9_busca_ordena_por_relevancia_antes_do_corte(tmp_path):
    base, indice = _base(tmp_path)
    fracos = [
        f"imposto citado uma vez no trecho comum numero {i}, com texto "
        "generico longo para alongar o documento inteiro sem relevancia."
        for i in range(250)
    ]
    melhor = "imposto " * 20 + "elisao fiscal direta."
    (base / "livro.md").write_text(
        "\n\n".join([*fracos, melhor]), encoding="utf-8"
    )
    build_index(base, indice)
    resultados = search_library(
        "imposto", limite=1, base_dir=base, index_path=indice,
        atualizar_indice=False,
    )
    assert resultados
    assert "elisao fiscal direta" in resultados[0]["trecho"]


def test_10_cruzar_avisa_cache_vencido_e_busca_por_termos(tmp_path, monkeypatch):
    import knowledge
    import server

    monkeypatch.setattr(server, "CACHE_DIR", tmp_path)
    monkeypatch.setattr(knowledge, "search_library", lambda *a, **k: [])
    velho = (datetime.now() - timedelta(days=30)).isoformat(timespec="seconds")
    (tmp_path / "LC_214_2025.json").write_text(json.dumps({
        "lei": "LC_214_2025",
        "url": "https://exemplo.invalid/lei",
        "baixado_em": velho,
        "paragrafos": ["O split payment recolhe o imposto na liquidacao."],
    }), encoding="utf-8")
    saida = server.cruzar_doutrina_legislacao("split imposto")
    assert "CACHE VENCIDO" in saida
    assert "split payment recolhe" in saida


def test_11_filtro_por_autor_antes_do_corte(tmp_path):
    base, indice = _base(tmp_path)
    fracos = "\n\n".join(
        f"imposto no trecho comum numero {i} de outro autor."
        for i in range(250)
    )
    (base / "a-outro.md").write_text(
        f"---\nautor: Outro Autor\n---\n\n{fracos}", encoding="utf-8"
    )
    (base / "b-alvo.md").write_text(
        "---\nautor: Autor Alvo\n---\n\nimposto com elisao do autor alvo.",
        encoding="utf-8",
    )
    build_index(base, indice)
    resultados = search_library(
        "imposto", limite=1, base_dir=base, index_path=indice,
        autor="Autor Alvo", atualizar_indice=False,
    )
    assert resultados
    assert resultados[0]["autor"] == "Autor Alvo"


def test_12_troca_com_data_preservada_reextrai_pelo_hash(tmp_path):
    base, indice = _base(tmp_path)
    arquivo = base / "nota.md"
    arquivo.write_text("conteudo velho sobre imposto.\n", encoding="utf-8")
    build_index(base, indice)
    stat = arquivo.stat()
    arquivo.write_text("conteudo novox sobre imposto.\n", encoding="utf-8")
    assert arquivo.stat().st_size == stat.st_size
    os.utime(arquivo, ns=(stat.st_atime_ns, stat.st_mtime_ns))
    stats = build_index(base, indice)
    assert stats["indexados"] == 1
    resultados = search_library(
        "novox", base_dir=base, index_path=indice, atualizar_indice=False
    )
    assert resultados


def test_13_busca_sem_escrita_nao_trava_com_escritor_ativo(tmp_path):
    base, indice = _base(tmp_path)
    (base / "nota.md").write_text(
        "imposto e elisao fiscal legal.\n", encoding="utf-8"
    )
    build_index(base, indice)
    stats = build_index(base, indice)
    assert stats["indexados"] == 0
    assert stats["reutilizados"] == 1

    escritor = connect_index(indice)
    try:
        modo = escritor.execute("PRAGMA journal_mode").fetchone()[0]
        assert modo.lower() == "wal"
        escritor.execute("BEGIN IMMEDIATE")
        escritor.execute(
            "UPDATE meta SET valor = valor WHERE chave = 'fts5'"
        )
        resultados = search_library(
            "imposto", base_dir=base, index_path=indice
        )
        assert resultados
    finally:
        escritor.rollback()
        escritor.close()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
