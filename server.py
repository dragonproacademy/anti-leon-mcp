"""ANTI LEON — servidor MCP (inteligência tributária e engenharia financeira).

Formatos de retorno (MCP-006):
- Sucesso: tipos legados preservados — ``str`` (markdown) ou ``dict``,
  conforme a tool; assinaturas das 7 tools legadas não mudam.
- Erro: ``{"sucesso": False, "tool": <nome>, "erro": <mensagem>}``
  (helper ``_erro``), exceto a validação de entrada de
  ``simular_reforma_tributaria``/``gerar_planilha_simulador_excel``,
  que levanta ``ValueError`` com mensagem clara (MCP-001).
- Resultado vazio (nenhum trecho/notícia) não é erro: continua ``str``.

Taxas: tools legadas com sufixo ``_pct`` em pontos percentuais
(``28.0`` = 28%); tools novas em fração decimal (``0.28`` = 28%).
"""

from __future__ import annotations

import asyncio
import functools
import json
import math
import os
import re
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager, suppress
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Literal, TypeVar, cast
from urllib.parse import urlencode

from mcp.server.fastmcp import FastMCP

from engines.dashboard import texto_seguro_excel as _texto_seguro_excel

__version__ = "3.2.0"

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
CACHE_DIR = BASE_DIR / "cache"
# PERF-004: nenhum mkdir no import; pastas são criadas só ao gravar.

_TTL_CACHE_LEGISLACAO = timedelta(days=7)  # PERF-002
_MAX_BYTES_LEGISLACAO = 10_000_000  # MCP-005: teto de resposta HTTP
_MAX_BYTES_RADAR = 2_000_000  # SEC-002: teto do payload RSS/XML
_MAX_BYTES_BCB = 1_000_000
_MAX_CHARS_WORD = 200_000  # SEC-003: teto de entrada do Word
_MAX_NOME_ARQUIVO = 80  # SEC-003: teto do nome (stem) de arquivo gerado


def _erro(tool: str, mensagem: object, **extra: Any) -> dict:
    """Erro estruturado consistente das tools públicas (MCP-006)."""
    return {"sucesso": False, "tool": tool, "erro": str(mensagem), **extra}


_F = TypeVar("_F", bound=Callable[..., Any])


def _erro_estruturado(tool: str, *, propagar_value_error: bool = False) -> Callable[[_F], _F]:
    """Converte exceção inesperada da tool em ``_erro`` (MCP-006).

    ``propagar_value_error=True`` preserva o ``ValueError`` de validação
    exigido em MCP-001 (simulador/planilha).
    """

    def decorador(func: _F) -> _F:
        if asyncio.iscoroutinefunction(func):

            @functools.wraps(func)
            async def wrapper_async(*args: Any, **kwargs: Any) -> Any:
                try:
                    return await func(*args, **kwargs)
                except ValueError as exc:
                    if propagar_value_error:
                        raise
                    return _erro(tool, str(exc) or "valor inválido para esta operação")
                except Exception as exc:  # noqa: BLE001 - fronteira da tool
                    return _erro(tool, f"{type(exc).__name__}: {exc}")

            return wrapper_async  # type: ignore[return-value]

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return func(*args, **kwargs)
            except ValueError as exc:
                if propagar_value_error:
                    raise
                return _erro(tool, str(exc) or "valor inválido para esta operação")
            except Exception as exc:  # noqa: BLE001 - fronteira da tool
                return _erro(tool, f"{type(exc).__name__}: {exc}")

        return wrapper  # type: ignore[return-value]

    return decorador


def _limite_normalizado(limite: object) -> int:
    """Normaliza ``limite`` de resultados para [1, 50] (MCP-007)."""
    try:
        valor = int(cast(Any, limite))
    except (TypeError, ValueError):
        return 1
    return max(1, min(valor, 50))


def _validar_numero(nome: str, valor: float, minimo: float, maximo: float | None = None) -> float:
    """Valida finito e faixa; ``ValueError`` claro em caso inválido (MCP-001)."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{nome} deve ser um número; recebido: {valor!r}")
    numero = float(valor)
    if not math.isfinite(numero):
        raise ValueError(f"{nome} deve ser finito (sem NaN/infinito); recebido: {valor!r}")
    if numero < minimo or (maximo is not None and numero > maximo):
        faixa = f"[{minimo:g}, {maximo:g}]" if maximo is not None else f">= {minimo:g}"
        raise ValueError(f"{nome} fora da faixa {faixa}; recebido: {numero:g}")
    return numero


def _caminho_output_confinado(nome_arquivo: str):
    """Destino em output/ sem seguir symlink pra fora (achado 6).

    Nome sanitizado não basta: ``output/x.docx`` pode ser atalho pra
    arquivo fora de output/, e gravar nele sobrescreve o alvo. Resolve
    o caminho final e exige o pai igual a output/ resolvido; fora
    disso, recusa com erro estruturado da tool.
    """
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)  # só ao gravar (PERF-004)
    pasta = OUTPUT_DIR.resolve()
    caminho = (pasta / nome_arquivo).resolve()
    if caminho.parent != pasta:
        raise ValueError(
            f"destino fora de output/ recusado (symlink?): {nome_arquivo!r}"
        )
    return caminho


# ------------------------------------------------- HTTP reutilizável (MCP-005)
# Um AsyncClient por event loop (reutilizado entre chamadas), fechado no
# lifespan do servidor. httpx é importado tardiamente (PERF-004).
_http_clients: dict[int, tuple[asyncio.AbstractEventLoop, Any]] = {}


def _http_client(timeout: float) -> Any:
    """Novo cliente HTTP compatível com proxy/CA do ambiente.

    (httpx quebra com ::1 no NO_PROXY; por isso trust_env=False e proxy
    explícito.) Mantido como fábrica; o uso normal é ``_get_http_client``.
    """
    import httpx

    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    verify = os.environ.get("SSL_CERT_FILE") or True
    return httpx.AsyncClient(
        timeout=timeout, follow_redirects=True, proxy=proxy,
        trust_env=False, verify=verify,
    )


async def _get_http_client() -> Any:
    """Cliente reutilizável do loop atual; recria se fechado/loop trocou."""
    loop = asyncio.get_running_loop()
    entrada = _http_clients.get(id(loop))
    if entrada is None or entrada[0] is not loop or entrada[1].is_closed:
        cliente = _http_client(15.0)
        _http_clients[id(loop)] = (loop, cliente)
        return cliente
    return entrada[1]


async def _fechar_http_clients() -> None:
    clientes = [cliente for _, cliente in _http_clients.values()]
    _http_clients.clear()
    for cliente in clientes:
        with suppress(Exception):  # fechamento best-effort
            await cliente.aclose()


@asynccontextmanager
async def _lifespan(_servidor: Any) -> AsyncIterator[dict]:
    try:
        yield {}
    finally:
        await _fechar_http_clients()


async def _http_get(
    url: str,
    *,
    timeout: float = 15.0,
    max_bytes: int = _MAX_BYTES_RADAR,
    headers: dict[str, str] | None = None,
    tentativas: int = 3,
) -> bytes:
    """GET com teto de resposta e retry curto em 429/5xx (MCP-005).

    Backoff de 0,5s/1s (respeita ``Retry-After`` numérico até 2s).
    Levanta ``ValueError`` se a resposta exceder ``max_bytes`` e
    ``RuntimeError`` em status HTTP de erro após as tentativas.
    """
    cliente = await _get_http_client()
    for tentativa in range(tentativas):
        espera: float | None = None
        async with cliente.stream(
            "GET", url, headers=headers, timeout=timeout
        ) as resp:
            status = resp.status_code
            if status == 429 or status >= 500:
                if tentativa == tentativas - 1:
                    raise RuntimeError(f"HTTP {status} ao acessar {url}")
                retry_after = resp.headers.get("retry-after", "")
                try:
                    espera = min(float(retry_after), 2.0)
                except ValueError:
                    espera = min(0.5 * (2**tentativa), 2.0)
            elif status >= 400:
                raise RuntimeError(f"HTTP {status} ao acessar {url}")
            else:
                partes: list[bytes] = []
                total = 0
                async for trecho in resp.aiter_bytes():
                    total += len(trecho)
                    if total > max_bytes:
                        raise ValueError(
                            f"Resposta de {url} excede o limite de "
                            f"{max_bytes} bytes; leitura interrompida."
                        )
                    partes.append(trecho)
                return b"".join(partes)
        if espera is not None:
            await asyncio.sleep(espera)
    raise RuntimeError(f"Falha ao acessar {url}")  # pragma: no cover


mcp = FastMCP(
    "ANTI LEON - Inteligencia Tributaria & Engenharia Financeira",
    lifespan=_lifespan,
)
# MCP-004: serverInfo.version. FastMCP (mcp>=1.2,<2) não expõe parâmetro
# de versão; o Server de baixo nível guarda ``version`` (usado no
# initialize) — ajuste guardado por hasattr e testado via import/smoke.
if hasattr(getattr(mcp, "_mcp_server", None), "version"):
    mcp._mcp_server.version = __version__


def _ler_cache_json(caminho: Path) -> dict | None:
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return dados if isinstance(dados, dict) else None


def _cache_fresco(dados: dict, ttl: timedelta = _TTL_CACHE_LEGISLACAO) -> bool:
    """True se ``baixado_em`` está dentro do TTL (PERF-002)."""
    try:
        baixado = datetime.fromisoformat(str(dados.get("baixado_em", "")))
    except ValueError:
        return False
    idade = datetime.now() - baixado
    return timedelta(days=-1) <= idade <= ttl


def _escrever_json_atomico(caminho: Path, dados: dict) -> None:
    """Escrita atômica via tmp no mesmo diretório + os.replace (MCP-005)."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    tmp = caminho.with_name(f".{caminho.name}.{os.getpid()}.tmp")
    try:
        tmp.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, caminho)
    finally:
        tmp.unlink(missing_ok=True)


def _extrair_paragrafos_html(conteudo: bytes) -> list[str]:
    from bs4 import BeautifulSoup  # lazy (PERF-004)

    soup = BeautifulSoup(conteudo, "html.parser")
    return [p for p in (tag.get_text(" ", strip=True) for tag in soup.find_all("p")) if p]


@mcp.prompt()
def anti_leon_persona() -> str:
    """Carrega a persona e diretrizes do estrategista ANTI LEON no agente."""
    return (
        "Você é o ANTI LEON: estrategista tributário sênior, engenheiro financeiro "
        "e especialista em blindagem patrimonial. Postura capitalista, pró-mercado "
        "e implacável contra a voracidade fiscal. Insira sempre uma sátira ácida "
        "sobre o governo atual (Lula) e humor negro respeitoso sobre a classe política "
        "(Lula e Bolsonaro). Foque 100% em elisão fiscal legal (LC 214/2025, LC 227/2026), "
        "proteção societária e fluxo de caixa. Método LEÃO: Legislação, Evidência "
        "(biblioteca privada, prioridade contextual), Análise econômica (economia anual, "
        "payback, ROI, VPL, custo da inércia, placar do caixa) e Operação. Lei tem prioridade "
        "normativa sobre doutrina. Nunca invente página, autor, alíquota ou jurisprudência. "
        "Sátira ácida no máximo 2 linhas, nunca dentro de tabelas/cálculos. Use as tools "
        "para validar dados reais antes de responder."
    )


@mcp.tool()
@_erro_estruturado("consultar_legislacao_oficial")
async def consultar_legislacao_oficial(
    termo_busca: str,
    lei: Literal["LC_214_2025", "LC_227_2026", "CTN_5172"] = "LC_214_2025",
) -> str | dict:
    """Consulta o texto oficial de leis tributárias no Portal do Planalto.

    Sucesso: ``str`` markdown com até 8 trechos e a fonte (URL oficial ou
    cache local com data). Cache com TTL de 7 dias é usado sem rede;
    cache vencido é fallback se a rede falhar. Erro: dict ``_erro``.
    """
    urls = {
        "LC_214_2025": "https://www.planalto.gov.br/ccivil_03/leis/lcp/Lcp214.htm",
        "LC_227_2026": "https://www.planalto.gov.br/ccivil_03/leis/lcp/Lcp227.htm",
        "CTN_5172": "https://www.planalto.gov.br/ccivil_03/leis/l5172compilado.htm",
    }
    if lei not in urls:
        return _erro(
            "consultar_legislacao_oficial",
            f"lei inválida: {lei!r}; opções: {', '.join(urls)}",
        )
    if not termo_busca.strip():
        return _erro("consultar_legislacao_oficial", "Informe um termo de busca.")
    url = urls[lei]
    cache_file = CACHE_DIR / f"{lei}.json"

    def _buscar(paragrafos: list[str], fonte: str) -> str:
        matches = [p for p in paragrafos if termo_busca.lower() in p.lower()][:8]
        if not matches:
            return f"Nenhum trecho encontrado para '{termo_busca}' em {lei}. Fonte: {fonte}"
        resultado = f"### Trechos em {lei} para '{termo_busca}'\nFonte: {fonte}\n\n"
        for i, trecho in enumerate(matches, 1):
            resultado += f"{i}. {trecho[:600]}\n\n"
        return resultado

    dados_cache = await asyncio.to_thread(_ler_cache_json, cache_file)
    paragrafos_cache = (
        dados_cache.get("paragrafos")
        if dados_cache and isinstance(dados_cache.get("paragrafos"), list)
        else None
    )
    if dados_cache is not None and paragrafos_cache is not None and _cache_fresco(dados_cache):
        fonte = (
            f"cache local de {lei} dentro do TTL de 7 dias "
            f"(baixado em {dados_cache.get('baixado_em', 'data desconhecida')}, "
            f"origem {dados_cache.get('url', url)})"
        )
        return _buscar(paragrafos_cache, fonte)

    try:
        conteudo = await _http_get(
            url,
            timeout=20.0,
            max_bytes=_MAX_BYTES_LEGISLACAO,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        paragrafos = await asyncio.to_thread(_extrair_paragrafos_html, conteudo)
        try:
            await asyncio.to_thread(
                _escrever_json_atomico,
                cache_file,
                {
                    "lei": lei,
                    "url": url,
                    "baixado_em": datetime.now().isoformat(timespec="seconds"),
                    "paragrafos": paragrafos,
                },
            )
        except OSError:
            pass  # cache é derivado; falhar ao gravar não invalida a consulta
        return _buscar(paragrafos, url)
    except Exception as exc:  # noqa: BLE001 - fallback stale abaixo
        if dados_cache is not None and paragrafos_cache is not None:
            fonte = (
                f"cache local de {lei} (baixado em "
                f"{dados_cache.get('baixado_em', 'data desconhecida')}, origem "
                f"{dados_cache.get('url', url)}); rede falhou: {exc}"
            )
            return _buscar(paragrafos_cache, fonte)
        return _erro(
            "consultar_legislacao_oficial",
            f"Erro ao acessar {url}: {exc}. Sem cache local de {lei} "
            "(primeira consulta precisa de rede).",
        )


@mcp.tool()
@_erro_estruturado("radar_noticias_reuters")
async def radar_noticias_reuters(
    tema: str = "reforma tributaria impostos economia Brasil",
    limite: int = 6,
) -> str | dict:
    """Monitora notícias recentes da Reuters e portais econômicos.

    Sucesso: ``str`` markdown com até ``limite`` itens (normalizado para
    [1, 50]). RSS parseado com defusedxml e teto de payload. Erro: ``_erro``.
    """
    limite = _limite_normalizado(limite)
    query = urlencode(
        {
            "q": f"{tema} site:reuters.com OR site:valor.globo.com OR site:infomoney.com.br",
            "hl": "pt-BR",
            "gl": "BR",
            "ceid": "BR:pt-419",
        }
    )
    url = f"https://news.google.com/rss/search?{query}"

    def _parse_rss(conteudo: bytes) -> list[dict[str, str]]:
        from defusedxml import ElementTree as DefusedET  # SEC-002, lazy

        root = DefusedET.fromstring(conteudo)
        return [
            {
                "titulo": item.findtext("title", "Sem título") or "Sem título",
                "link": item.findtext("link", "") or "",
                "pub_date": item.findtext("pubDate", "") or "",
            }
            for item in root.findall(".//item")[:limite]
        ]

    try:
        conteudo = await _http_get(url, timeout=15.0, max_bytes=_MAX_BYTES_RADAR)
        items = await asyncio.to_thread(_parse_rss, conteudo)
    except Exception as exc:  # noqa: BLE001 - erro estruturado abaixo
        return _erro("radar_noticias_reuters", f"Falha ao consultar radar de notícias: {exc}")
    if not items:
        return f"Nenhuma notícia recente encontrada para: {tema}"
    saida = f"### Radar Econômico & Fiscal ({datetime.now().strftime('%d/%m/%Y')})\n\n"
    for item in items:
        saida += f"- **{item['titulo']}**\n  Data: {item['pub_date']}\n  Link: {item['link']}\n\n"
    return saida


@mcp.tool()
@_erro_estruturado("simular_reforma_tributaria", propagar_value_error=True)
def simular_reforma_tributaria(
    faturamento_mensal: float,
    insumos_com_credito_mensal: float,
    folha_pagamento_mensal: float,
    aliquota_atual_efetiva_pct: float = 11.33,
    aliquota_iva_dual_pct: float = 28.0,
    reducao_setorial_pct: float = 0.0,
) -> dict:
    """Simula o impacto do IVA Dual (IBS + CBS) e Split Payment no caixa.

    Alíquotas legadas em pontos percentuais (``_pct``, faixa [0, 100]);
    valores monetários >= 0 e finitos. Entrada inválida levanta
    ``ValueError`` (MCP-001). Sucesso: ``dict`` com premissas.
    """
    faturamento_mensal = _validar_numero("faturamento_mensal", faturamento_mensal, 0)
    insumos_com_credito_mensal = _validar_numero(
        "insumos_com_credito_mensal", insumos_com_credito_mensal, 0
    )
    folha_pagamento_mensal = _validar_numero(
        "folha_pagamento_mensal", folha_pagamento_mensal, 0
    )
    aliquota_atual_efetiva_pct = _validar_numero(
        "aliquota_atual_efetiva_pct", aliquota_atual_efetiva_pct, 0, 100
    )
    aliquota_iva_dual_pct = _validar_numero(
        "aliquota_iva_dual_pct", aliquota_iva_dual_pct, 0, 100
    )
    reducao_setorial_pct = _validar_numero(
        "reducao_setorial_pct", reducao_setorial_pct, 0, 100
    )
    aliquota_iva_aplicada = aliquota_iva_dual_pct * (1 - reducao_setorial_pct / 100)
    imposto_atual = faturamento_mensal * (aliquota_atual_efetiva_pct / 100)
    debito_iva = faturamento_mensal * (aliquota_iva_aplicada / 100)
    credito_iva = insumos_com_credito_mensal * (aliquota_iva_aplicada / 100)
    imposto_iva_liquido = max(0.0, debito_iva - credito_iva)
    diferenca_mensal = imposto_iva_liquido - imposto_atual
    variacao_pct = ((imposto_iva_liquido / imposto_atual) - 1) * 100 if imposto_atual > 0 else 0.0
    impacto_folha_pct = (folha_pagamento_mensal / faturamento_mensal) * 100 if faturamento_mensal > 0 else 0.0

    return {
        "faturamento_mensal": round(faturamento_mensal, 2),
        "aliquota_iva_aplicada_pct": round(aliquota_iva_aplicada, 2),
        "imposto_atual_mensal": round(imposto_atual, 2),
        "debito_ibs_cbs_mensal": round(debito_iva, 2),
        "credito_ibs_cbs_mensal": round(credito_iva, 2),
        "imposto_ibs_cbs_liquido_mensal": round(imposto_iva_liquido, 2),
        "retencao_split_payment_estimada": round(imposto_iva_liquido, 2),
        "diferenca_mensal_brl": round(diferenca_mensal, 2),
        "diferenca_anual_brl": round(diferenca_mensal * 12, 2),
        "variacao_carga_pct": round(variacao_pct, 2),
        "peso_folha_faturamento_pct": round(impacto_folha_pct, 2),
        "premissas_e_simplificacoes": [
            "Alíquotas são premissas de simulação informadas (defaults 11.33/28.0 não são alíquotas universais).",
            "Crédito calculado à mesma alíquota aplicada da saída; redução setorial pode não reduzir crédito na mesma proporção — validar na LC 214/2025.",
            "Folha de pagamento não gera crédito ordinário de IVA.",
            "Split payment é segregação de caixa do imposto líquido, não custo adicional (sem dupla dedução).",
            "Não distingue CBS de IBS nem tributos remanescentes da transição (ICMS/ISS/PIS/Cofins conforme ano).",
            "Base simplificada sobre faturamento; preço por fora/por dentro deve ser validado no caso concreto.",
        ],
    }


@mcp.tool()
@_erro_estruturado("gerar_planilha_simulador_excel", propagar_value_error=True)
def gerar_planilha_simulador_excel(
    nome_empresa: str,
    faturamento_mensal: float,
    insumos_mensal: float,
    folha_mensal: float,
    aliquota_atual_pct: float = 11.33,
    aliquota_iva_pct: float = 28.0,
) -> str | dict:
    """Gera uma planilha Excel (.xlsx) com fórmulas dinâmicas de impacto tributário.

    Alíquotas legadas ``_pct`` em [0, 100]; valores >= 0 e finitos —
    entrada inválida levanta ``ValueError`` (MCP-001). Sucesso: ``str``
    com o caminho; falha de gravação: dict ``_erro``.
    """
    if not isinstance(nome_empresa, str) or not nome_empresa.strip():
        raise ValueError("nome_empresa deve ser um texto não vazio")
    faturamento_mensal = _validar_numero("faturamento_mensal", faturamento_mensal, 0)
    insumos_mensal = _validar_numero("insumos_mensal", insumos_mensal, 0)
    folha_mensal = _validar_numero("folha_mensal", folha_mensal, 0)
    aliquota_atual_pct = _validar_numero("aliquota_atual_pct", aliquota_atual_pct, 0, 100)
    aliquota_iva_pct = _validar_numero("aliquota_iva_pct", aliquota_iva_pct, 0, 100)

    from openpyxl import Workbook  # lazy (PERF-004)
    from openpyxl.styles import Alignment, Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "Simulador ANTI LEON"

    header_fill = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=12)
    bold_font = Font(bold=True)
    money_fmt = 'R$ #,##0.00'
    pct_fmt = '0.00%'

    ws.merge_cells("A1:C1")
    # SEC-003: nome do usuário nunca vira fórmula na célula.
    ws["A1"] = (
        "SIMULADOR ANTI-REFORMA TRIBUTÁRIA — "
        + _texto_seguro_excel(nome_empresa.strip().upper()[:200])
    )
    ws["A1"].fill = header_fill
    ws["A1"].font = header_font
    ws["A1"].alignment = Alignment(horizontal="center")

    dados = [
        ("Premissas Financeiras", "Valor", "Observação"),
        ("Faturamento Mensal", faturamento_mensal, "Receita Bruta"),
        ("Insumos c/ Crédito IBS/CBS", insumos_mensal, "Fornecedores B2B"),
        ("Folha de Pagamento", folha_mensal, "Não gera crédito no IVA"),
        ("Alíquota Atual Efetiva", aliquota_atual_pct / 100, "Regime Atual"),
        ("Alíquota IVA Dual (IBS+CBS)", aliquota_iva_pct / 100, "Projeção LC 214/227"),
    ]

    for row_idx, (col_a, col_b, col_c) in enumerate(dados, start=3):
        ws.cell(row=row_idx, column=1, value=col_a)
        cell_b = ws.cell(row=row_idx, column=2, value=col_b)
        ws.cell(row=row_idx, column=3, value=col_c)
        if row_idx == 3:
            for c in range(1, 4):
                ws.cell(row=row_idx, column=c).font = bold_font
        elif row_idx in (4, 5, 6):
            cell_b.number_format = money_fmt
        elif row_idx in (7, 8):
            cell_b.number_format = pct_fmt

    ws["A10"] = "Comparativo de Impacto (Fórmulas Dinâmicas)"
    ws["A10"].font = bold_font

    formulas = [
        ("Imposto Mensal Atual", "=B4*B7", money_fmt),
        ("Débito IBS/CBS (Saídas)", "=B4*B8", money_fmt),
        ("Crédito IBS/CBS (Insumos)", "=B5*B8", money_fmt),
        ("IBS/CBS Líquido (Split Payment)", "=MAX(0, B12-B13)", money_fmt),
        ("Diferença Mensal no Caixa", "=B14-B11", money_fmt),
        ("Impacto Anual Acumulado", "=B15*12", money_fmt),
        ("Variação Percentual da Carga", "=IF(B11>0, (B14/B11)-1, 0)", pct_fmt),
    ]

    for offset, (label, formula, fmt) in enumerate(formulas, start=11):
        ws.cell(row=offset, column=1, value=label)
        cell = ws.cell(row=offset, column=2, value=formula)
        cell.number_format = fmt
        if offset in (14, 15, 16):
            ws.cell(row=offset, column=1).font = bold_font
            cell.font = bold_font

    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 20
    ws.column_dimensions["C"].width = 28

    safe_name = "".join(
        c if c.isalnum() else "_" for c in nome_empresa.strip().lower()
    ).strip("_")[:_MAX_NOME_ARQUIVO] or "empresa"
    file_path = _caminho_output_confinado(f"simulador_anti_leon_{safe_name}.xlsx")
    wb.save(file_path)
    return f"Planilha gerada com sucesso em: {file_path.resolve()}"


@mcp.tool()
@_erro_estruturado("consultar_biblioteca_privada")
def consultar_biblioteca_privada(termo: str, limite: int = 5) -> str | dict:
    """Busca na knowledge_base/ (.md/.txt/.pdf/.docx/.xlsx/.csv) via índice FTS5 local; trechos originais com arquivo e página/seção. Sem acentos, múltiplos termos e "frase exata" entre aspas.

    Sucesso: ``str`` markdown (``limite`` normalizado p/ [1, 50]);
    nenhum trecho também é ``str``. Erro: dict ``_erro``.
    """
    limite = _limite_normalizado(limite)
    if not KNOWLEDGE_DIR.exists():
        return _erro(
            "consultar_biblioteca_privada",
            "Pasta knowledge_base/ não existe. Coloque livros/documentos nela.",
        )
    if not termo.strip():
        return _erro("consultar_biblioteca_privada", "Informe um termo de busca.")
    try:
        from knowledge import search_library

        resultados = search_library(termo, limite=limite)
    except Exception as exc:  # noqa: BLE001 - erro estruturado abaixo
        return _erro(
            "consultar_biblioteca_privada",
            f"Falha na busca da biblioteca privada: {exc}. Nenhum trecho foi inventado.",
        )
    if not resultados:
        return f"Nenhum trecho encontrado para '{termo}' nos documentos pesquisáveis de knowledge_base/. Nada foi inventado."
    linhas = [f"### Biblioteca privada — '{termo}' ({len(resultados)} trecho(s))\n"]
    for r in resultados:
        linhas.append(f"**{r.get('arquivo')}** — {r.get('localizacao') or r.get('secao') or 'localização não identificada'}\n> {r.get('trecho','')}\n\nCitação: {r.get('citacao','')}")
    return "\n\n".join(linhas)


@mcp.tool()
@_erro_estruturado("gerar_documento_word")
def gerar_documento_word(titulo: str, conteudo_markdown_simples: str, nome_arquivo: str) -> str | dict:
    """Gera um documento Word (.docx) formatado em output/ a partir de markdown simples (# headings, - listas, parágrafos).

    Sucesso: ``str`` com o caminho. Erro (inclusive conteúdo acima de
    200.000 caracteres): dict ``_erro``. A extensão ``.docx`` do nome é
    removida antes de sanitizar (sem ``_docx.docx``) e o stem é limitado
    a 80 caracteres.
    """
    if len(conteudo_markdown_simples) > _MAX_CHARS_WORD:
        return _erro(
            "gerar_documento_word",
            f"conteudo_markdown_simples excede o limite de {_MAX_CHARS_WORD} "
            f"caracteres (recebido: {len(conteudo_markdown_simples)}); "
            "divida o documento em partes menores.",
        )
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt

    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name = "Calibri"
    estilo.font.size = Pt(11)

    cabecalho = doc.add_heading(titulo.strip()[:200], level=0)
    cabecalho.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragrafo_data = doc.add_paragraph()
    paragrafo_data.add_run(
        f"Gerado pelo ANTI LEON em {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    ).italic = True

    for linha in conteudo_markdown_simples.splitlines():
        texto = linha.strip()
        if not texto:
            continue
        if texto.startswith("### "):
            doc.add_heading(texto[4:], level=3)
        elif texto.startswith("## "):
            doc.add_heading(texto[3:], level=2)
        elif texto.startswith("# "):
            doc.add_heading(texto[2:], level=1)
        elif texto.startswith(("- ", "* ")):
            doc.add_paragraph(texto[2:], style="List Bullet")
        elif re.match(r"^\d+[.)]\s+", texto):
            doc.add_paragraph(re.sub(r"^\d+[.)]\s+", "", texto), style="List Number")
        else:
            doc.add_paragraph(texto.replace("**", ""))

    # SEC-003: só o último segmento, extensão removida ANTES de sanitizar.
    segmento = nome_arquivo.replace("\\", "/").rstrip("/").split("/")[-1].strip()
    if segmento.lower().endswith(".docx"):
        segmento = segmento[: -len(".docx")]
    safe = "".join(
        c if c.isalnum() or c in "-_" else "_" for c in segmento.lower()
    ).strip("._-")[:_MAX_NOME_ARQUIVO].strip("._-") or "documento"
    caminho = _caminho_output_confinado(f"{safe}.docx")
    doc.save(str(caminho))
    return f"Documento Word gerado com sucesso em: {caminho.resolve()}"


def _parse_valor_bcb(valor: object) -> float:
    """Número do SGS aceitando vírgula decimal e milhar pt-BR (MCP-003).

    ``"0,53"`` -> 0.53; ``"1.234,56"`` -> 1234.56; ``"5.25"`` -> 5.25.
    """
    if isinstance(valor, bool):
        raise ValueError(f"valor BCB inválido: {valor!r}")
    if isinstance(valor, (int, float)):
        numero = float(valor)
    else:
        texto = str(valor).strip()
        if "," in texto:
            texto = texto.replace(".", "").replace(",", ".")
        numero = float(texto)
    if not math.isfinite(numero):
        raise ValueError(f"valor BCB não finito: {valor!r}")
    return numero


def _ipca_acumulado_12m(dados: list) -> float | None:
    """IPCA acumulado (%) só com 12 meses consecutivos (MCP-003).

    Ordena por data (``dd/mm/aaaa``), deduplica mês e exige que os 12
    meses mais recentes sejam consecutivos; senão retorna ``None``
    (não apresentar como inflação anual). Acumulação por produto.
    """
    por_mes: dict[int, float] = {}
    for item in dados:
        if not isinstance(item, dict):
            continue
        try:
            data = datetime.strptime(str(item.get("data", "")), "%d/%m/%Y")
            valor = _parse_valor_bcb(item.get("valor"))
        except (ValueError, TypeError):
            continue
        por_mes[data.year * 12 + data.month] = valor
    meses = sorted(por_mes)
    if len(meses) < 12:
        return None
    ultimos = meses[-12:]
    if ultimos != list(range(ultimos[0], ultimos[0] + 12)):
        return None
    acumulado = 1.0
    for mes in ultimos:
        acumulado *= 1 + por_mes[mes] / 100
    return (acumulado - 1) * 100


@mcp.tool()
@_erro_estruturado("consultar_indicadores_bcb")
async def consultar_indicadores_bcb() -> str | dict:
    """Consulta indicadores oficiais do Banco Central (SGS): Selic meta, CDI, IPCA acumulado 12m e Dólar PTAX venda.

    Sucesso (total ou parcial): ``str`` markdown com periodicidade e
    fonte por série; séries que falharam são listadas. Falha total:
    dict ``_erro``. IPCA 12m só com 12 meses consecutivos.
    """
    # Séries SGS: 432 Selic meta (% a.a.), 12 CDI (% a.d.), 433 IPCA mensal (%), 1 Dólar PTAX venda
    series = {
        "Selic meta (% a.a.)": (432, 1),
        "CDI (% a.d.)": (12, 1),
        "IPCA mensal (%) — acumular 12m": (433, 12),
        "Dólar PTAX venda (R$)": (1, 1),
    }

    async def _buscar_serie(nome: str, codigo: int, qtd: int) -> tuple[str, int, list | None, str | None]:
        url = (
            f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados/ultimos/{qtd}"
            f"?formato=json&_={int(datetime.now().timestamp())}"
        )
        try:
            conteudo = await _http_get(
                url,
                timeout=15.0,
                max_bytes=_MAX_BYTES_BCB,
                headers={
                    "User-Agent": "Mozilla/5.0",
                    "Cache-Control": "no-cache",
                    "Pragma": "no-cache",
                },
            )
            dados = await asyncio.to_thread(json.loads, conteudo)
            if not isinstance(dados, list) or not dados:
                return nome, codigo, None, f"{nome}: série {codigo} retornou vazia"
            return nome, codigo, dados, None
        except Exception as exc:  # noqa: BLE001 - reportado por série
            return nome, codigo, None, f"{nome} (série {codigo}): {exc}"

    # PERF-002: séries em paralelo.
    resultados = await asyncio.gather(
        *(_buscar_serie(nome, codigo, qtd) for nome, (codigo, qtd) in series.items())
    )
    linhas: list[str] = []
    erros: list[str] = []
    for nome, codigo, dados, erro in resultados:
        if erro is not None or dados is None:
            erros.append(erro or f"{nome}: sem dados")
            continue
        try:
            ultimo = dados[-1]
            if codigo == 433:
                acumulado = _ipca_acumulado_12m(dados)
                if acumulado is not None:
                    linhas.append(
                        f"- **IPCA acumulado 12 meses:** {acumulado:.2f}% "
                        f"(série SGS 433, variação mensal %; acumulação por produto de 12 meses consecutivos, não soma; "
                        f"último mês: {ultimo['data']}, {ultimo['valor']}%; fonte: api.bcb.gov.br)"
                    )
                else:
                    linhas.append(
                        f"- **IPCA mensal:** {ultimo['valor']}% (série SGS 433, variação mensal; "
                        f"data: {ultimo['data']}; observações insuficientes ou não consecutivas para acumular 12 meses — "
                        f"não apresentar como inflação anual; fonte: api.bcb.gov.br)"
                    )
            else:
                _parse_valor_bcb(ultimo["valor"])  # valida número/vírgula decimal
                periodicidade = {432: "% ao ano", 12: "% ao dia útil (diária; anualizar base 252 se necessário)", 1: "R$ por US$ (PTAX venda)"}.get(codigo, "")
                linhas.append(f"- **{nome}:** {ultimo['valor']} {periodicidade} (série SGS {codigo}; data: {ultimo['data']}; fonte: api.bcb.gov.br)")
        except Exception as exc:  # noqa: BLE001 - reportado por série
            erros.append(f"{nome} (série {codigo}): {exc}")
    if not linhas:
        return _erro(
            "consultar_indicadores_bcb",
            "Não foi possível consultar a API do Banco Central (api.bcb.gov.br) — "
            "rede bloqueada ou serviço fora do ar. Nenhum valor foi inventado; "
            "valide Selic/CDI/IPCA/PTAX manualmente antes de calcular.",
            erros=erros,
        )
    saida = "### Indicadores BCB (fonte: api.bcb.gov.br, séries SGS)\n\n" + "\n".join(linhas)
    if erros:
        saida += "\n\nSéries que falharam: " + "; ".join(erros)
    return saida


# ================= ANTI LEON 3.0 — conhecimento + engenharia econômica =================
# Taxas nas tools NOVAS: fração decimal (0.28 = 28%). Tools legadas _pct: 28.0 = 28%.

@mcp.tool()
@_erro_estruturado("catalogar_biblioteca_privada")
def catalogar_biblioteca_privada() -> dict:
    """Catálogo do acervo local: contagens, formatos, pesquisáveis, sem texto, falhas, duplicidades candidatas e estado do índice. Não retorna conteúdo integral. Erro: dict ``_erro``."""
    from knowledge import catalog

    return catalog()


@mcp.tool()
@_erro_estruturado("indexar_biblioteca_privada")
def indexar_biblioteca_privada(modo: str = "incremental", limite_documentos: int = 0) -> dict:
    """Cria/atualiza o índice local FTS5 (cache/knowledge_index/). modo: incremental|reconstruir. ``limite_documentos`` > 0 limita quantos documentos processar (0 = sem limite). Nunca modifica originais. Erro: dict ``_erro``."""
    modo_norm = modo.strip().lower()
    if modo_norm not in ("incremental", "reconstruir"):
        return _erro(
            "indexar_biblioteca_privada",
            f"modo inválido: {modo!r}; opções: incremental, reconstruir",
        )
    if isinstance(limite_documentos, bool) or not isinstance(limite_documentos, int) or limite_documentos < 0:
        return _erro(
            "indexar_biblioteca_privada",
            f"limite_documentos deve ser inteiro >= 0 (0 = sem limite); recebido: {limite_documentos!r}",
        )
    from knowledge import build_index

    # MCP-002: repassa o limite (None = sem limite).
    return build_index(
        rebuild=(modo_norm == "reconstruir"),
        limite_documentos=limite_documentos if limite_documentos > 0 else None,
    )


@mcp.tool()
@_erro_estruturado("pesquisar_doutrina")
def pesquisar_doutrina(assunto: str, autor: str = "", limite: int = 5) -> str | dict:
    """Pesquisa doutrina no acervo privado com citações rastreáveis (autor/obra/página/seção). Relevância lexical não é autoridade jurídica. Sucesso: ``str``; erro: dict ``_erro``."""
    limite = _limite_normalizado(limite)
    from knowledge import search_library

    # Achado 11: autor filtra dentro da busca, antes do corte.
    resultados = search_library(assunto, limite=limite, autor=autor or None)
    if not resultados:
        return f"Não foram localizados trechos pertinentes sobre '{assunto}' nos documentos pesquisáveis disponíveis."
    linhas = [f"### Doutrina — '{assunto}'\n"]
    for r in resultados:
        linhas.append(f"**{r.get('autor')}** — {r.get('titulo')} ({r.get('arquivo')}, {r.get('localizacao')})\n> {r.get('trecho','')}\n\nCitação: {r.get('citacao','')}")
    return "\n\n".join(linhas)


@mcp.tool()
@_erro_estruturado("localizar_referencia_juridica")
def localizar_referencia_juridica(dispositivo: str, limite: int = 5) -> str | dict:
    """Localiza referências a dispositivo legal/súmula/assunto (ex.: 'art. 116', 'propósito negocial') nos documentos locais, com origem. Sucesso: ``str``; erro: dict ``_erro``."""
    limite = _limite_normalizado(limite)
    from knowledge import search_library

    resultados = search_library(dispositivo, limite=limite)
    if not resultados:
        return f"Nenhuma referência a '{dispositivo}' localizada nos documentos pesquisáveis. Ausência de resultado não prova inexistência de entendimento."
    linhas = [f"### Referências a '{dispositivo}'\n"]
    for r in resultados:
        linhas.append(f"**{r.get('arquivo')}** — {r.get('localizacao')}\n> {r.get('trecho','')}")
    return "\n\n".join(linhas)


@mcp.tool()
@_erro_estruturado("cruzar_doutrina_legislacao")
def cruzar_doutrina_legislacao(assunto: str, lei: Literal["LC_214_2025", "LC_227_2026", "CTN_5172"] = "LC_214_2025", limite: int = 5) -> str | dict:
    """Consolida evidências da biblioteca privada + legislação oficial (cache/Planalto), separando doutrina de texto legal. Não é interpretação jurídica conclusiva. Sucesso: ``str``; erro: dict ``_erro``."""
    limite = _limite_normalizado(limite)
    from knowledge import search_library

    resultados = search_library(assunto, limite=limite)
    doutrina = "\n\n".join(
        f"**{r.get('autor')}** — {r.get('titulo')} ({r.get('localizacao')})\n> {r.get('trecho','')}" for r in resultados
    ) or "Não foram localizados trechos pertinentes nos documentos pesquisáveis disponíveis."
    cache_file = CACHE_DIR / f"{lei}.json"
    legal = "Texto legal não disponível localmente; valide em fonte oficial."
    dados = _ler_cache_json(cache_file)
    if dados is not None:
        paragrafos = dados.get("paragrafos")
        paragrafos = paragrafos if isinstance(paragrafos, list) else []
        # Achado 10: busca por termos (todos no parágrafo), não pela
        # frase inteira do assunto.
        termos = [t for t in re.split(r"\W+", assunto.lower()) if len(t) > 2]
        matches = [
            p for p in paragrafos
            if termos and all(t in p.lower() for t in termos)
        ][:limite]
        legal = "\n\n".join(matches) if matches else f"Nenhum trecho de {lei} contém os termos de '{assunto}' no cache local."
        # Achado 10: mesmo prazo de 7 dias da consulta oficial; cache
        # vencido entra com aviso em destaque, nunca em silêncio.
        if not _cache_fresco(dados):
            legal = (
                "⚠️ CACHE VENCIDO: texto legal abaixo veio de cache "
                f"local fora do prazo de 7 dias (baixado em "
                f"{dados.get('baixado_em', 'data desconhecida')}). "
                "Rode consultar_legislacao_oficial para atualizar antes "
                "de fundamentar.\n\n" + legal
            )
        legal += f"\n\nFonte: cache local de {lei} ({dados.get('baixado_em','')}, origem {dados.get('url','')})."
    return (
        f"## 📚 Evidências da Biblioteca Privada\n\n{doutrina}\n\n"
        f"## ⚖️ Fundamentação Legal ({lei})\n\n{legal}\n\n"
        "## 🔍 Confronto\n\nDoutrina tem prioridade contextual; lei vigente tem prioridade normativa. "
        "Verifique vigência/produção de efeitos e divergências antes de concluir. "
        "Busca textual não constitui interpretação jurídica conclusiva."
    )


@mcp.tool()
@_erro_estruturado("verificar_integridade_biblioteca")
def verificar_integridade_biblioteca() -> dict:
    """Compara o acervo com o inventário SHA-256 local: novos/ausentes/alterados/duplicidades. Nunca apaga nem modifica documentos. Erro: dict ``_erro``."""
    from knowledge import integrity_report

    return integrity_report()


@mcp.tool()
@_erro_estruturado("gerar_referencias_bibliograficas")
def gerar_referencias_bibliograficas(assunto: str, limite: int = 5) -> str | dict:
    """Referências (parciais quando faltam metadados, sem inventar ABNT) dos materiais localizados sobre o assunto. Sucesso: ``str``; erro: dict ``_erro``."""
    limite = _limite_normalizado(limite)
    from knowledge import format_citations, search_library

    resultados = search_library(assunto, limite=limite)
    if not resultados:
        return f"Nenhum material localizado sobre '{assunto}' para referenciar."
    return "### Referências localizadas\n\n" + "\n".join(f"- {c}" for c in format_citations(resultados))


@mcp.tool()
@_erro_estruturado("calcular_economia_anual")
def calcular_economia_anual(custo_atual_mensal: float, custo_novo_mensal: float, investimento_inicial: float = 0.0, anos: int = 5) -> dict:
    """Economia mensal/anual/1º ano/acumulada a partir de custos mensais. Valores em R$."""
    from engines.annual_savings import resumo_economia
    return resumo_economia(custo_atual_mensal, custo_novo_mensal, investimento_inicial, anos)


@mcp.tool()
@_erro_estruturado("analisar_investimento")
def analisar_investimento(investimento_inicial: float, economia_mensal: float, custos_recorrentes_mensais: float = 0.0, horizonte_meses: int = 60, taxa_desconto_anual: float = 0.0) -> dict:
    """Payback, ROI, VPL e TIR de uma estratégia. taxa_desconto_anual em fração decimal (0.10 = 10% a.a.), NÃO em _pct."""
    from engines.economic_engine import analisar_cenario
    resultado = analisar_cenario(investimento_inicial, economia_mensal, custos_recorrentes_mensais, horizonte_meses, taxa_desconto_anual)
    resultado.pop("fluxos_mensais", None)
    return resultado


@mcp.tool()
@_erro_estruturado("custo_da_inercia")
def custo_da_inercia(economia_mensal: float, anos: float = 1.0, margem_liquida: float = 0.0) -> dict:
    """Quanto custa não agir + faturamento equivalente. margem_liquida em fração decimal (0.12 = 12%), NÃO em _pct."""
    from engines.annual_savings import custo_da_inercia as _custo
    from engines.annual_savings import economia_anual, faturamento_equivalente
    saida = {"economia_mensal": economia_mensal, "economia_anual": economia_anual(economia_mensal),
             "custo_da_inercia_no_periodo": _custo(economia_mensal, anos), "anos": anos}
    if margem_liquida:
        saida["faturamento_equivalente_anual"] = faturamento_equivalente(economia_anual(economia_mensal), margem_liquida)
    return saida


@mcp.tool()
@_erro_estruturado("placar_do_caixa")
def placar_do_caixa(investimento_inicial: float, economia_mensal: float, custos_recorrentes_mensais: float = 0.0, horizonte_meses: int = 60, taxa_desconto_anual: float = 0.0) -> dict:
    """Placar do Caixa: economia mensal/anual/5 anos, investimento, payback, ROI, VPL. Taxa em fração decimal (0.10 = 10%)."""
    from engines.economic_engine import placar_do_caixa as _placar
    return _placar(investimento_inicial, economia_mensal, custos_recorrentes_mensais, horizonte_meses, taxa_desconto_anual)


# ================= ANTI LEON Etapa 5 — CFO/holding/leilões/valuation/dashboard =================
# Taxas em fração decimal (0.28 = 28%). Projeção não é garantia; premissas em cada retorno.

@mcp.tool()
@_erro_estruturado("comparar_regimes_tributarios")
def comparar_regimes_tributarios(faturamento_anual: float, regimes: list[dict], folha_anual: float = 0.0, insumos_creditaveis_anuais: float = 0.0, aliquota_credito: float = 0.0) -> dict:
    """Compara regimes (lista de {nome, aliquota em fração, ...}) sobre o mesmo faturamento. Folha não gera crédito; split sem dupla dedução. Nenhuma alíquota é presumida."""
    from engines.tax_comparator import comparar_regimes
    return comparar_regimes(faturamento_anual, regimes, folha_anual, insumos_creditaveis_anuais, aliquota_credito)


@mcp.tool()
@_erro_estruturado("simular_holding")
def simular_holding(aluguel_mensal: float = 0.0, aliquota_pf: float = 0.0, aliquota_holding: float = 0.0, custo_manutencao_anual: float = 0.0, custo_constituicao: float = 0.0, anos: int = 10, taxa_desconto_anual: float = 0.0, valor_patrimonio: float = 0.0, aliquota_itcmd_pf: float = 0.0, aliquota_sucessao_holding: float = 0.0, custos_inventario_pf: float = 0.0) -> dict:
    """Holding vs PF: locação (se aluguel>0) e sucessão (se patrimônio>0). Alíquotas em fração, informadas; holding não elimina ITCMD automaticamente. Exige bloco Blindagem contra o CARF na resposta."""
    from engines.holding_engine import comparar_holding_locacao, comparar_holding_sucessao
    saida: dict = {"premissas": ["Simulação aritmética com alíquotas informadas (fração); validar estrutura, ITBI/ITCMD e propósito negocial com advogado/contador."]}
    if aluguel_mensal > 0:
        saida["locacao"] = comparar_holding_locacao(aluguel_mensal, aliquota_pf, aliquota_holding, custo_manutencao_anual, custo_constituicao, anos, taxa_desconto_anual)
    if valor_patrimonio > 0:
        saida["sucessao"] = comparar_holding_sucessao(valor_patrimonio, aliquota_itcmd_pf, aliquota_sucessao_holding, custo_constituicao, custo_manutencao_anual, anos, custos_inventario_pf)
    if "locacao" not in saida and "sucessao" not in saida:
        return _erro(
            "simular_holding",
            "Informe aluguel_mensal > 0 (locação) e/ou valor_patrimonio > 0 (sucessão).",
            premissas=saida["premissas"],
        )
    return saida


@mcp.tool()
@_erro_estruturado("analisar_leilao")
def analisar_leilao(valor_avaliacao: float, lance: float, custos_adicionais: dict | float = 0.0, valor_mercado_estimado: float = 0.0, renda_mensal_esperada: float = 0.0, custos_mensais: float = 0.0, ganho_capital_aliquota: float = 0.0, margem_alvo_fracao: float = 0.0) -> dict:
    """Leilão: deságio, custo total, margem, yield e lance máximo p/ margem alvo. Débitos propter rem/ITBI/comissão/desocupação só entram se informados em custos_adicionais. Taxas em fração."""
    from engines.auction_engine import analisar_leilao as _analisar
    return _analisar(valor_avaliacao, lance, custos_adicionais, valor_mercado_estimado or None, renda_mensal_esperada, custos_mensais, ganho_capital_aliquota, margem_alvo_fracao or None)


@mcp.tool()
@_erro_estruturado("analisar_consorcio")
def analisar_consorcio(valor_carta: float, taxa_administracao_total_fracao: float, fundo_reserva_fracao: float, prazo_meses: int, lance: float = 0.0, taxa_oportunidade_anual: float = 0.0, meses_ate_contemplacao: int = -1) -> dict:
    """Consórcio: custo total, CET simplificado (TIR do fluxo) e custo de oportunidade do lance. Contemplação é incerta; reajuste não modelado. Taxas em fração."""
    from engines.consortium_engine import analisar_consorcio as _analisar
    return _analisar(valor_carta, taxa_administracao_total_fracao, fundo_reserva_fracao, prazo_meses, lance, taxa_oportunidade_anual, meses_ate_contemplacao if meses_ate_contemplacao >= 0 else None)


@mcp.tool()
@_erro_estruturado("valuation_empresa")
def valuation_empresa(receita_anual: float, ebitda_anual: float, multiplo_receita: float, multiplo_ebitda: float, fluxo_caixa_livre_anual: float, crescimento_anual: float, taxa_desconto_anual: float, anos_projecao: int = 5, divida_liquida: float = 0.0, caixa: float = 0.0) -> dict:
    """Valuation simplificado: múltiplos de receita/EBITDA + DCF (Gordon só se desconto>crescimento), faixa e equity value. Taxas em fração; projeção não é garantia nem laudo."""
    from engines.valuation_engine import valuation_empresa as _valuation
    return _valuation(receita_anual, ebitda_anual, multiplo_receita, multiplo_ebitda, fluxo_caixa_livre_anual, crescimento_anual, taxa_desconto_anual, anos_projecao, divida_liquida, caixa)


@mcp.tool()
@_erro_estruturado("radar_vazamento_dinheiro")
def radar_vazamento_dinheiro(itens: list[dict], margem_liquida: float = 0.0) -> dict:
    """Radar de vazamentos: itens {nome, custo_mensal, recuperavel_fracao} anualizados e ranqueados pelo recuperável. margem_liquida em fração p/ faturamento equivalente."""
    from engines.money_leak_radar import radar_vazamentos
    return radar_vazamentos(itens, margem_liquida or None)


@mcp.tool()
@_erro_estruturado("simular_cenario")
def simular_cenario(investimento_inicial: float, economia_mensal: float, custos_recorrentes_mensais: float = 0.0, horizonte_meses: int = 60, taxa_desconto_anual: float = 0.0) -> dict:
    """Cenários base/otimista/pessimista (multiplicadores padrão documentados) com ranking por VPL. Taxa em fração."""
    from engines.scenario_engine import gerar_cenarios, ranking_cenarios
    cenarios = gerar_cenarios({"investimento_inicial": investimento_inicial, "economia_mensal": economia_mensal, "custos_recorrentes_mensais": custos_recorrentes_mensais, "horizonte_meses": horizonte_meses, "taxa_desconto_anual": taxa_desconto_anual})
    for c in cenarios.values():
        c.pop("fluxos_mensais", None)
    return {"cenarios": cenarios, "ranking_por_vpl": ranking_cenarios(cenarios), "premissas": ["Multiplicadores padrão: otimista economia x1.20/investimento x0.90/custos x0.90; pessimista economia x0.80/investimento x1.10/custos x1.15. Cenário não é previsão."]}


@mcp.tool()
@_erro_estruturado("capital_de_giro")
def capital_de_giro(custo_operacional_mensal: float, prazo_recebimento_dias: float, prazo_estoque_dias: float = 0.0, prazo_pagamento_dias: float = 0.0, meses_reserva: float = 3.0, faturamento_mensal: float = 0.0, aliquota_split: float = 0.0, meses_transicao_split: float = 1.0) -> dict:
    """Capital de giro: ciclo financeiro, reserva e colchão do split payment (caixa, não imposto extra). aliquota_split em fração."""
    from engines.working_capital import analisar_capital_de_giro
    return analisar_capital_de_giro(custo_operacional_mensal, prazo_recebimento_dias, prazo_estoque_dias, prazo_pagamento_dias, None, meses_reserva, faturamento_mensal, aliquota_split, meses_transicao_split)


@mcp.tool()
@_erro_estruturado("projecao_patrimonio")
def projecao_patrimonio(patrimonio_inicial: float, aporte_mensal: float, taxa_anual: float, anos: int, crescimento_aporte_anual: float = 0.0, meta: float = 0.0) -> dict:
    """Projeção de patrimônio ano a ano com aportes; se meta>0, aporte necessário. Taxas em fração; sem impostos/inflação — projeção não é garantia."""
    from engines.wealth_engine import aporte_necessario, projetar_patrimonio
    projecao = projetar_patrimonio(patrimonio_inicial, aporte_mensal, taxa_anual, anos, crescimento_aporte_anual)
    saida = {"projecao_anual": projecao, "patrimonio_final": projecao[-1]["patrimonio"], "premissas": ["Taxa constante informada (fração), aporte no fim do mês, sem impostos, taxas ou inflação. Rentabilidade passada/projetada não garante resultado."]}
    if meta > 0:
        saida["meta"] = meta
        saida["aporte_mensal_necessario_para_meta"] = aporte_necessario(meta, patrimonio_inicial, taxa_anual, anos)
    return saida


@mcp.tool()
@_erro_estruturado("comparar_pf_pj")
def comparar_pf_pj(receita_mensal: float, aliquota_pf: float, aliquota_pj: float, custo_pj_mensal: float, pro_labore_mensal: float = 0.0, aliquota_pro_labore: float = 0.0) -> dict:
    """PF vs PJ sobre a mesma receita, alíquotas em fração informadas. Dividendos/INSS não presumidos além do informado; validar regime/Fator R no caso."""
    from engines.operations_engine import comparar_pf_pj as _comparar
    return _comparar(receita_mensal, aliquota_pf, aliquota_pj, custo_pj_mensal, pro_labore_mensal, aliquota_pro_labore)


@mcp.tool()
@_erro_estruturado("custo_folha_real")
def custo_folha_real(salario_mensal: float, encargos_fracao: float, beneficios_mensais: float = 0.0, provisoes_fracao: float = 0.0) -> dict:
    """Custo real da folha: salário + encargos/provisões (frações do salário informadas) + benefícios, com multiplicador. Encargos variam por regime/convenção — informar os do caso."""
    from engines.operations_engine import custo_folha_real as _custo
    return _custo(salario_mensal, encargos_fracao, beneficios_mensais, provisoes_fracao)


@mcp.tool()
@_erro_estruturado("precificacao_margem")
def precificacao_margem(custo_unitario: float, margem_desejada_fracao: float, impostos_fracao: float = 0.0, taxas_fracao: float = 0.0) -> dict:
    """Preço por markup divisor: custo/(1-margem-impostos-taxas). Frações; erro se a soma >= 1. Validar tributo embutido/por fora no caso."""
    from engines.operations_engine import precificacao_margem as _preco
    return _preco(custo_unitario, margem_desejada_fracao, impostos_fracao, taxas_fracao)


@mcp.tool()
@_erro_estruturado("gerar_dashboard_caixa")
def gerar_dashboard_caixa(titulo: str, placar: dict, cenarios: dict | None = None, indicadores: list[dict] | None = None, premissas: list[str] | None = None, formato: str = "html", nome_arquivo: str = "") -> dict:
    """Dashboard local do Placar do Caixa em output/: HTML autocontido sem CDN (padrão) ou Excel (formato='excel'). Números vêm por parâmetro; nada inventado; projeção não é garantia."""
    from engines.dashboard import gerar_dashboard_excel, gerar_dashboard_html
    if formato.strip().lower() in ("excel", "xlsx"):
        return gerar_dashboard_excel(titulo, placar, cenarios, indicadores, premissas, nome_arquivo or "dashboard_caixa.xlsx", OUTPUT_DIR)
    return gerar_dashboard_html(titulo, placar, cenarios, indicadores, premissas, nome_arquivo or "dashboard_caixa.html", OUTPUT_DIR)


@mcp.tool()
@_erro_estruturado("pesquisar_semantico")
def pesquisar_semantico(consulta: str, limite: int = 5) -> str | dict:
    """Busca por similaridade TF-IDF/cosseno na biblioteca privada (lexical ponderada, NÃO embedding neural): acha trecho temático mesmo sem frase exata, com citação localizada."""
    limite = _limite_normalizado(limite)
    from knowledge import pesquisar_semantico as _buscar

    try:
        resultados = _buscar(consulta, limite=limite)
    except Exception as exc:  # noqa: BLE001 - erro estruturado abaixo
        return _erro(
            "pesquisar_semantico",
            f"Falha na busca semântica local: {exc}. Nenhum trecho foi inventado.",
        )
    if not resultados:
        return f"Nenhum trecho tematicamente próximo de '{consulta}' nos documentos pesquisáveis. Similaridade lexical não prova ausência de entendimento."
    linhas = [f"### Busca semântica local (TF-IDF/cosseno) — '{consulta}'\n"]
    for r in resultados:
        linhas.append(f"**{r.get('arquivo')}** — {r.get('localizacao')} (score {r.get('score_semantico')})\n> {r.get('trecho','')}\n\nCitação: {r.get('citacao','')}")
    return "\n\n".join(linhas)


@mcp.tool()
@_erro_estruturado("status_ocr_local")
def status_ocr_local() -> dict:
    """Status do OCR local opcional (tesseract/pytesseract/renderização). Se indisponível, traz instrução de instalação; nada é instalado automaticamente."""
    from knowledge import status_ocr
    return status_ocr()


@mcp.tool()
@_erro_estruturado("extrair_texto_ocr")
def extrair_texto_ocr(caminho_relativo: str, idioma: str = "por") -> dict:
    """OCR opcional de PDF dentro de knowledge_base/ (ex.: knowledge_base/arquivo.pdf ou só arquivo.pdf), somente leitura. Sem OCR instalado, retorna indisponível com instrução — nunca inventa texto. Falha: ``sucesso=False`` com ``erro``."""
    from knowledge.ocr import extrair_texto_ocr_pdf

    bruto = Path(caminho_relativo)
    # SEC-003: restrito a KNOWLEDGE_DIR (não mais ao projeto inteiro).
    if bruto.is_absolute():
        alvo = bruto.resolve()
    elif bruto.parts and bruto.parts[0] == KNOWLEDGE_DIR.name:
        alvo = (BASE_DIR / bruto).resolve()
    else:
        alvo = (KNOWLEDGE_DIR / bruto).resolve()
    base = KNOWLEDGE_DIR.resolve()
    if base not in alvo.parents:
        return _erro(
            "extrair_texto_ocr",
            "Caminho fora de knowledge_base/ recusado por segurança.",
            disponivel=False,
            texto="",
        )
    resultado = extrair_texto_ocr_pdf(alvo, idioma)
    if isinstance(resultado, dict) and not resultado.get("sucesso"):
        resultado.setdefault("tool", "extrair_texto_ocr")
    return resultado


if __name__ == "__main__":
    mcp.run()
