"""Cobertura de server.py com mocks — sem rede e sem acervo real (TEST-002).

Planalto/Reuters/BCB são simulados com transporte httpx falso injetado
em ``server._http_client``; Excel/Word escrevem em ``tmp_path`` via
``OUTPUT_DIR``/``CACHE_DIR`` monkeypatched. Os testes afirmam o
comportamento especificado na auditoria (validação, ``\\n`` real,
limites normalizados, cache com TTL, confinamento do OCR, sanitização
de fórmula): erro pode vir como exceção ``ValueError`` ou como retorno
estruturado com ``erro``/``sucesso=False``.
"""

from __future__ import annotations

import asyncio
import json
import math
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

import httpx
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import knowledge  # noqa: E402
import server  # noqa: E402


# ------------------------------------------------------------------ mocks
class TransporteFalso(httpx.AsyncBaseTransport):
    """Transporte httpx falso: registra chamadas e concorrência máxima."""

    def __init__(self, handler, atraso: float = 0.0):
        self.handler = handler
        self.atraso = atraso
        self.chamadas: list[str] = []
        self._ativas = 0
        self.max_concorrentes = 0

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        self.chamadas.append(str(request.url))
        self._ativas += 1
        self.max_concorrentes = max(self.max_concorrentes, self._ativas)
        try:
            if self.atraso:
                await asyncio.sleep(self.atraso)
            resposta = self.handler(request)
            if isinstance(resposta, Exception):
                raise resposta
            return resposta
        finally:
            self._ativas -= 1


def instalar_transporte(monkeypatch, handler, atraso: float = 0.0):
    transporte = TransporteFalso(handler, atraso=atraso)
    monkeypatch.setattr(
        server,
        "_http_client",
        lambda timeout: httpx.AsyncClient(
            transport=transporte, follow_redirects=True
        ),
    )
    return transporte


def _eh_erro(resultado) -> bool:
    if isinstance(resultado, dict):
        return bool(resultado.get("erro")) or resultado.get("sucesso") is False
    if isinstance(resultado, str):
        texto = resultado.lower()
        return any(
            marca in texto
            for marca in ("erro", "excede", "limite", "recusad", "inválid",
                          "invalido", "não permitido", "nao permitido")
        )
    return False


def chamar_esperando_erro(funcao, *args, **kwargs):
    try:
        resultado = funcao(*args, **kwargs)
    except (ValueError, TypeError):
        return None
    assert _eh_erro(resultado), f"esperava erro estruturado, veio: {resultado!r}"
    return resultado


# ------------------------------------------------------- simular inválido
@pytest.mark.parametrize(
    "alteracao",
    [
        {"faturamento_mensal": -1.0},
        {"insumos_com_credito_mensal": -1.0},
        {"folha_pagamento_mensal": -1.0},
        {"aliquota_atual_efetiva_pct": -0.1},
        {"aliquota_iva_dual_pct": -1.0},
        {"aliquota_iva_dual_pct": 100.01},
        {"aliquota_atual_efetiva_pct": 101.0},
        {"reducao_setorial_pct": -1.0},
        {"reducao_setorial_pct": 101.0},
        {"faturamento_mensal": math.nan},
        {"aliquota_iva_dual_pct": math.nan},
        {"faturamento_mensal": math.inf},
    ],
)
def test_simular_reforma_invalido_e_erro(alteracao):
    base = {
        "faturamento_mensal": 100000.0,
        "insumos_com_credito_mensal": 40000.0,
        "folha_pagamento_mensal": 25000.0,
    }
    chamar_esperando_erro(
        server.simular_reforma_tributaria, **{**base, **alteracao}
    )


def test_simular_reforma_valido_continua_ok():
    resultado = server.simular_reforma_tributaria(100000, 40000, 25000)
    assert resultado["imposto_ibs_cbs_liquido_mensal"] == pytest.approx(16800.0)


# ------------------------------------------- SYN-001: \\n literal proibido
_RESULTADO_DOUTRINA = {
    "arquivo": "livro-sintetico.md",
    "extensao": ".md",
    "titulo": "Planejamento Tributário Sintético",
    "autor": "Autora Sintética de Teste",
    "ano": 2099,
    "pagina": 12,
    "secao": "Capítulo 1 — Fundamentos",
    "localizacao": "p. 12 (marcador de página do arquivo)",
    "trecho": "A elisão fiscal lícita exige substância econômica.",
    "citacao": "Autora Sintética de Teste. Planejamento Tributário Sintético.",
    "score": 1.0,
}


@pytest.fixture()
def doutrina_mockada(monkeypatch, tmp_path):
    monkeypatch.setattr(
        knowledge, "search_library",
        lambda *a, **k: [{**_RESULTADO_DOUTRINA}],
    )
    monkeypatch.setattr(
        knowledge, "format_citations",
        lambda resultados: [r["citacao"] for r in resultados],
    )
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / "LC_214_2025.json").write_text(
        json.dumps(
            {
                "lei": "LC_214_2025",
                "url": "https://www.planalto.gov.br/ccivil_03/leis/lcp/Lcp214.htm",
                "baixado_em": datetime.now().isoformat(timespec="seconds"),
                "paragrafos": ["Art. 1º A elisão fiscal sintética é lícita."],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(server, "CACHE_DIR", cache)
    return cache


@pytest.mark.parametrize(
    "chamada",
    [
        lambda: server.pesquisar_doutrina("elisão"),
        lambda: server.localizar_referencia_juridica("elisão"),
        lambda: server.cruzar_doutrina_legislacao("elisão"),
        lambda: server.gerar_referencias_bibliograficas("elisão"),
    ],
)
def test_tools_conhecimento_sem_barra_n_literal(doutrina_mockada, chamada):
    saida = chamada()
    assert "\\n" not in saida  # regressão SYN-001: quebra é quebra de verdade
    assert "\n" in saida


# ------------------------------------------------------------- radar mock
def _rss(quantidade: int) -> str:
    itens = "".join(
        f"<item><title>Notícia sintética {i}</title>"
        f"<link>https://example.invalid/{i}</link>"
        f"<pubDate>Mon, 21 Dec 2026 10:00:00 GMT</pubDate></item>"
        for i in range(quantidade)
    )
    return f'<?xml version="1.0"?><rss><channel>{itens}</channel></rss>'


def _contar_noticias(saida: str) -> int:
    return saida.count("- **Notícia sintética")


def test_radar_reuters_mock_e_limite_normalizado(monkeypatch):
    instalar_transporte(
        monkeypatch,
        lambda request: httpx.Response(200, text=_rss(80)),
    )
    saida = asyncio.run(server.radar_noticias_reuters("reforma", limite=3))
    assert _contar_noticias(saida) == 3
    assert "https://example.invalid/0" in saida

    # Limite absurdo é normalizado (teto), não despeja o feed inteiro.
    saida = asyncio.run(server.radar_noticias_reuters("reforma", limite=1000))
    assert 1 <= _contar_noticias(saida) <= 50 < 80

    # Limite zero/negativo é normalizado para o mínimo, sem erro nem vazio.
    for limite in (0, -5):
        saida = asyncio.run(
            server.radar_noticias_reuters("reforma", limite=limite)
        )
        assert _contar_noticias(saida) == 1


def test_radar_reuters_falha_de_rede_e_erro_legivel(monkeypatch):
    instalar_transporte(
        monkeypatch,
        lambda request: httpx.ConnectError("sem rede sintética", request=request),
    )
    saida = asyncio.run(server.radar_noticias_reuters("reforma"))
    assert _eh_erro(saida) or "falha" in saida.lower()


# -------------------------------------------------------- legislação/cache
_HTML_PLANALTO = (
    "<html><body>"
    "<p>Art. 1º O split payment sintético segrega o imposto.</p>"
    "<p>Art. 2º Outro dispositivo sem o termo.</p>"
    "</body></html>"
)


def _gravar_cache(cache: Path, baixado_em: datetime, paragrafos: list[str]):
    cache.mkdir(parents=True, exist_ok=True)
    (cache / "LC_214_2025.json").write_text(
        json.dumps(
            {
                "lei": "LC_214_2025",
                "url": "https://www.planalto.gov.br/ccivil_03/leis/lcp/Lcp214.htm",
                "baixado_em": baixado_em.isoformat(timespec="seconds"),
                "paragrafos": paragrafos,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def test_legislacao_planalto_mock_grava_cache(monkeypatch, tmp_path):
    cache = tmp_path / "cache"
    cache.mkdir()
    monkeypatch.setattr(server, "CACHE_DIR", cache)
    transporte = instalar_transporte(
        monkeypatch, lambda request: httpx.Response(200, text=_HTML_PLANALTO)
    )
    saida = asyncio.run(server.consultar_legislacao_oficial("split payment"))
    assert "split payment sintético" in saida
    assert len(transporte.chamadas) == 1
    gravado = json.loads((cache / "LC_214_2025.json").read_text(encoding="utf-8"))
    assert any("split payment" in p for p in gravado["paragrafos"])


def test_legislacao_cache_fresco_ttl_sem_rede(monkeypatch, tmp_path):
    cache = tmp_path / "cache"
    _gravar_cache(
        cache, datetime.now(), ["Trecho em cache fresco sobre elisão."]
    )
    monkeypatch.setattr(server, "CACHE_DIR", cache)
    transporte = instalar_transporte(
        monkeypatch,
        lambda request: httpx.ConnectError("não deveria chamar", request=request),
    )
    saida = asyncio.run(server.consultar_legislacao_oficial("elisão"))
    assert "cache fresco" in saida
    assert transporte.chamadas == []  # dentro do TTL: nem tenta a rede


def test_legislacao_cache_velho_rebusca_e_fallback(monkeypatch, tmp_path):
    cache = tmp_path / "cache"
    _gravar_cache(
        cache,
        datetime.now() - timedelta(days=365),
        ["Trecho em cache velho sobre elisão."],
    )
    monkeypatch.setattr(server, "CACHE_DIR", cache)

    # TTL vencido + rede ok: rebusca no Planalto (mock) e usa o texto novo.
    transporte = instalar_transporte(
        monkeypatch, lambda request: httpx.Response(200, text=_HTML_PLANALTO)
    )
    saida = asyncio.run(server.consultar_legislacao_oficial("split payment"))
    assert "split payment sintético" in saida
    assert len(transporte.chamadas) == 1

    # TTL vencido + rede fora: fallback para o cache, com a data identificada.
    _gravar_cache(
        cache,
        datetime.now() - timedelta(days=365),
        ["Trecho em cache velho sobre elisão."],
    )
    instalar_transporte(
        monkeypatch,
        lambda request: httpx.ConnectError("planalto fora", request=request),
    )
    saida = asyncio.run(server.consultar_legislacao_oficial("elisão"))
    assert "cache velho" in saida
    assert "cache" in saida.lower()


# ------------------------------------------------------------------- BCB
def _serie_bcb(codigo: int, ipca: list[dict]):
    dados = {
        432: [{"data": "19/12/2026", "valor": "15,00"}],
        12: [{"data": "19/12/2026", "valor": "0,055"}],
        1: [{"data": "19/12/2026", "valor": "5,4321"}],
        433: ipca,
    }
    return dados[codigo]


def _handler_bcb(ipca: list[dict], falhar: set[int] | None = None):
    falhar = falhar or set()

    def handler(request: httpx.Request) -> httpx.Response:
        codigo = int(re.search(r"bcdata\.sgs\.(\d+)", str(request.url)).group(1))
        if codigo in falhar:
            return httpx.Response(500, text="erro sintético")
        return httpx.Response(200, json=_serie_bcb(codigo, ipca))

    return handler


def _ipca_meses(meses: list[tuple[int, int]], valor: str = "0,50"):
    return [
        {"data": f"01/{mes:02d}/{ano}", "valor": valor} for mes, ano in meses
    ]


def test_bcb_gather_mock_virgula_e_ipca_12m(monkeypatch):
    ipca = _ipca_meses([(mes, 2025) for mes in range(1, 13)])  # consecutivos
    transporte = instalar_transporte(
        monkeypatch, _handler_bcb(ipca), atraso=0.05
    )
    saida = asyncio.run(server.consultar_indicadores_bcb())
    assert len(transporte.chamadas) == 4
    assert transporte.max_concorrentes >= 2  # gather, não fila sequencial
    assert "15" in saida
    assert "5,4321" in saida or "5.4321" in saida
    # 12 x 0,50% acumulados por produto: (1,005^12 - 1) = 6,17% (vírgula lida)
    assert "6,17" in saida or "6.17" in saida


def test_bcb_ipca_meses_nao_consecutivos_nao_acumula(monkeypatch):
    # 12 observações, mas falta dez/2025: não é janela de 12 meses.
    meses = [(mes, 2025) for mes in range(1, 12)] + [(1, 2026)]
    instalar_transporte(monkeypatch, _handler_bcb(_ipca_meses(meses)))
    saida = asyncio.run(server.consultar_indicadores_bcb())
    texto = saida.lower()
    assert "ipca" in texto
    acumulado_falso = "acumulado 12" in texto and not any(
        aviso in texto
        for aviso in ("não consecutiv", "nao consecutiv", "insuficien",
                      "não apresentar", "nao apresentar", "janela")
    )
    assert not acumulado_falso, saida


def test_bcb_falha_parcial_reporta_sem_inventar(monkeypatch):
    ipca = _ipca_meses([(mes, 2025) for mes in range(1, 13)])
    instalar_transporte(monkeypatch, _handler_bcb(ipca, falhar={1}))
    saida = asyncio.run(server.consultar_indicadores_bcb())
    assert "selic" in saida.lower()
    assert "falh" in saida.lower() or "erro" in saida.lower()


# ------------------------------------------------------------------ Word
@pytest.fixture()
def output_tmp(monkeypatch, tmp_path):
    destino = tmp_path / "output"
    destino.mkdir()
    monkeypatch.setattr(server, "OUTPUT_DIR", destino)
    return destino


def test_word_nome_sem_extensao_dupla(output_tmp):
    saida = server.gerar_documento_word("Parecer", "# Título\nTexto.", "parecer.docx")
    assert (output_tmp / "parecer.docx").is_file()
    assert not (output_tmp / "parecer.docx.docx").exists()
    assert "parecer.docx" in saida
    assert "parecer.docx.docx" not in saida

    server.gerar_documento_word("Minuta", "Texto.", "minuta")
    assert (output_tmp / "minuta.docx").is_file()


def test_word_nome_com_traversal_fica_no_output(output_tmp, tmp_path):
    server.gerar_documento_word("Parecer", "Texto.", "../../fora.docx")
    assert not (tmp_path / "fora.docx").exists()
    gerados = list(output_tmp.glob("*.docx"))
    assert len(gerados) == 1
    assert gerados[0].parent == output_tmp


def test_word_teto_de_conteudo(output_tmp):
    conteudo_gigante = "x" * 2_000_000
    chamar_esperando_erro(
        server.gerar_documento_word, "Parecer", conteudo_gigante, "gigante"
    )
    assert not (output_tmp / "gigante.docx").exists()


# ------------------------------------------------------------------- OCR
@pytest.mark.parametrize(
    "caminho",
    [
        "../../etc/passwd",
        "/etc/passwd",
        "server.py",
        "output/qualquer.pdf",
        "knowledge_base/../server.py",
        "tests/fixtures/knowledge_base/livro-sintetico.md",
    ],
)
def test_ocr_fora_da_knowledge_recusado(caminho):
    resultado = server.extrair_texto_ocr(caminho)
    assert resultado["sucesso"] is False
    erro = str(resultado.get("erro", "")).lower()
    assert any(
        marca in erro
        for marca in ("fora", "recus", "knowledge", "confin", "permitid")
    ), resultado


# ----------------------------------------------------------------- Excel
def test_excel_nome_empresa_formula_sanitizada(output_tmp):
    from openpyxl import load_workbook

    nome_malicioso = '=HYPERLINK("https://example.invalid","clique")'
    saida = server.gerar_planilha_simulador_excel(
        nome_malicioso, 100000, 40000, 25000
    )
    gerados = list(output_tmp.glob("*.xlsx"))
    assert len(gerados) == 1
    assert str(gerados[0]) in saida or gerados[0].name in saida

    wb = load_workbook(gerados[0])
    ws = wb.active
    # O nome da empresa nunca vira fórmula executável na planilha.
    assert ws["A1"].data_type != "f"
    assert not str(ws["A1"].value or "").startswith("=")
    formulas = {
        celula.coordinate
        for linha in ws.iter_rows()
        for celula in linha
        if celula.data_type == "f"
    }
    assert formulas <= {f"B{linha}" for linha in range(11, 18)}
    # As fórmulas legítimas do simulador continuam vivas.
    assert ws["B14"].data_type == "f"


def test_excel_nome_empresa_traversal_fica_no_output(output_tmp, tmp_path):
    server.gerar_planilha_simulador_excel("../../evil", 100000, 40000, 25000)
    assert not (tmp_path / "evil.xlsx").exists()
    assert len(list(output_tmp.glob("*.xlsx"))) == 1
