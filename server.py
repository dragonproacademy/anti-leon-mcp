import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Literal

import httpx
from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

mcp = FastMCP("ANTI LEON - Inteligencia Tributaria & Engenharia Financeira")


def _http_client(timeout: float) -> httpx.AsyncClient:
    """Cliente HTTP compativel com proxy/CA do ambiente (httpx quebra com ::1 no NO_PROXY)."""
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    verify = os.environ.get("SSL_CERT_FILE") or True
    return httpx.AsyncClient(timeout=timeout, follow_redirects=True, proxy=proxy, trust_env=False, verify=verify)

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)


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
async def consultar_legislacao_oficial(
    termo_busca: str,
    lei: Literal["LC_214_2025", "LC_227_2026", "CTN_5172"] = "LC_214_2025",
) -> str:
    """Consulta o texto oficial de leis tributárias no Portal do Planalto."""
    urls = {
        "LC_214_2025": "https://www.planalto.gov.br/ccivil_03/leis/lcp/Lcp214.htm",
        "LC_227_2026": "https://www.planalto.gov.br/ccivil_03/leis/lcp/Lcp227.htm",
        "CTN_5172": "https://www.planalto.gov.br/ccivil_03/leis/l5172compilado.htm",
    }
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

    try:
        async with _http_client(20.0) as client:
            resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        paragrafos = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
        paragrafos = [p for p in paragrafos if p]
        cache_file.write_text(
            json.dumps(
                {"lei": lei, "url": url, "baixado_em": datetime.now().isoformat(timespec="seconds"), "paragrafos": paragrafos},
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        return _buscar(paragrafos, url)
    except Exception as e:
        if cache_file.exists():
            try:
                dados = json.loads(cache_file.read_text(encoding="utf-8"))
                fonte = f"cache local de {lei} (baixado em {dados.get('baixado_em', 'data desconhecida')}, origem {dados.get('url', url)}); rede falhou: {e}"
                return _buscar(dados.get("paragrafos", []), fonte)
            except Exception as cache_err:
                return f"Erro ao acessar {url}: {e}. Cache local ilegível: {cache_err}"
        return f"Erro ao acessar {url}: {e}. Sem cache local de {lei} (primeira consulta precisa de rede)."


@mcp.tool()
async def radar_noticias_reuters(
    tema: str = "reforma tributaria impostos economia Brasil",
    limite: int = 6,
) -> str:
    """Monitora notícias recentes da Reuters e portais econômicos."""
    query = httpx.URL("https://news.google.com/rss/search").copy_merge_params(
        {
            "q": f"{tema} site:reuters.com OR site:valor.globo.com OR site:infomoney.com.br",
            "hl": "pt-BR",
            "gl": "BR",
            "ceid": "BR:pt-419",
        }
    )
    try:
        async with _http_client(15.0) as client:
            resp = await client.get(str(query))
            resp.raise_for_status()
        root = ET.fromstring(resp.text)
        items = root.findall(".//item")[:limite]
        if not items:
            return f"Nenhuma notícia recente encontrada para: {tema}"
        saida = f"### Radar Econômico & Fiscal ({datetime.now().strftime('%d/%m/%Y')})\n\n"
        for item in items:
            titulo = item.findtext("title", "Sem título")
            link = item.findtext("link", "")
            pub_date = item.findtext("pubDate", "")
            saida += f"- **{titulo}**\n  Data: {pub_date}\n  Link: {link}\n\n"
        return saida
    except Exception as e:
        return f"Falha ao consultar radar de notícias: {str(e)}"


@mcp.tool()
def simular_reforma_tributaria(
    faturamento_mensal: float,
    insumos_com_credito_mensal: float,
    folha_pagamento_mensal: float,
    aliquota_atual_efetiva_pct: float = 11.33,
    aliquota_iva_dual_pct: float = 28.0,
    reducao_setorial_pct: float = 0.0,
) -> dict:
    """Simula o impacto do IVA Dual (IBS + CBS) e Split Payment no caixa."""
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
def gerar_planilha_simulador_excel(
    nome_empresa: str,
    faturamento_mensal: float,
    insumos_mensal: float,
    folha_mensal: float,
    aliquota_atual_pct: float = 11.33,
    aliquota_iva_pct: float = 28.0,
) -> str:
    """Gera uma planilha Excel (.xlsx) com fórmulas dinâmicas de impacto tributário."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Simulador ANTI LEON"

    header_fill = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=12)
    bold_font = Font(bold=True)
    money_fmt = 'R$ #,##0.00'
    pct_fmt = '0.00%'

    ws.merge_cells("A1:C1")
    ws["A1"] = f"SIMULADOR ANTI-REFORMA TRIBUTÁRIA — {nome_empresa.upper()}"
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

    safe_name = "".join(c if c.isalnum() else "_" for c in nome_empresa.lower())
    file_path = OUTPUT_DIR / f"simulador_anti_leon_{safe_name}.xlsx"
    wb.save(file_path)
    return f"Planilha gerada com sucesso em: {file_path.resolve()}"


@mcp.tool()
def consultar_biblioteca_privada(termo: str, limite: int = 5) -> str:
    """Busca na knowledge_base/ (.md/.txt/.pdf/.docx/.xlsx/.csv) via índice FTS5 local; trechos originais com arquivo e página/seção. Sem acentos, múltiplos termos e "frase exata" entre aspas."""
    if not KNOWLEDGE_DIR.exists():
        return "Pasta knowledge_base/ não existe. Coloque livros/documentos nela."
    if not termo.strip():
        return "Informe um termo de busca."
    try:
        from knowledge import search_library
        resultados = search_library(termo, limite=limite)
    except Exception as e:
        return f"Falha na busca da biblioteca privada: {e}. Nenhum trecho foi inventado."
    if not resultados:
        return f"Nenhum trecho encontrado para '{termo}' nos documentos pesquisáveis de knowledge_base/. Nada foi inventado."
    linhas = [f"### Biblioteca privada — '{termo}' ({len(resultados)} trecho(s))\n"]
    for r in resultados:
        linhas.append(f"**{r.get('arquivo')}** — {r.get('localizacao') or r.get('secao') or 'localização não identificada'}\n> {r.get('trecho','')}\n\nCitação: {r.get('citacao','')}")
    return "\n\n".join(linhas)


@mcp.tool()
def gerar_documento_word(titulo: str, conteudo_markdown_simples: str, nome_arquivo: str) -> str:
    """Gera um documento Word (.docx) formatado em output/ a partir de markdown simples (# headings, - listas, parágrafos)."""
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt

    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name = "Calibri"
    estilo.font.size = Pt(11)

    cabecalho = doc.add_heading(titulo, level=0)
    cabecalho.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(f"Gerado pelo ANTI LEON em {datetime.now().strftime('%d/%m/%Y %H:%M')}").italic = True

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

    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in nome_arquivo.strip().lower())
    if not safe.endswith(".docx"):
        safe += ".docx"
    caminho = OUTPUT_DIR / safe
    doc.save(caminho)
    return f"Documento Word gerado com sucesso em: {caminho.resolve()}"


@mcp.tool()
async def consultar_indicadores_bcb() -> str:
    """Consulta indicadores oficiais do Banco Central (SGS): Selic meta, CDI, IPCA acumulado 12m e Dólar PTAX venda."""
    # Séries SGS: 432 Selic meta (% a.a.), 12 CDI (% a.d.), 433 IPCA mensal (%), 1 Dólar PTAX venda
    series = {
        "Selic meta (% a.a.)": (432, 1),
        "CDI (% a.d.)": (12, 1),
        "IPCA mensal (%) — acumular 12m": (433, 12),
        "Dólar PTAX venda (R$)": (1, 1),
    }
    linhas: list[str] = []
    erros: list[str] = []
    async with _http_client(15.0) as client:
        for nome, (codigo, qtd) in series.items():
            url = (
                f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados/ultimos/{qtd}"
                f"?formato=json&_={int(datetime.now().timestamp())}"
            )
            try:
                resp = await client.get(
                    url,
                    headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache", "Pragma": "no-cache"},
                )
                resp.raise_for_status()
                dados = resp.json()
                if not dados:
                    erros.append(f"{nome}: série {codigo} retornou vazia")
                    continue
                if codigo == 433 and len(dados) >= 12:
                    acumulado = 1.0
                    for item in dados:
                        acumulado *= 1 + float(item["valor"]) / 100
                    linhas.append(
                        f"- **IPCA acumulado 12 meses:** {(acumulado - 1) * 100:.2f}% "
                        f"(série SGS 433, variação mensal %; acumulação por produto de 12 meses, não soma; "
                        f"último mês: {dados[-1]['data']}, {dados[-1]['valor']}%; fonte: api.bcb.gov.br)"
                    )
                elif codigo == 433:
                    ultimo = dados[-1]
                    linhas.append(
                        f"- **IPCA mensal:** {ultimo['valor']}% (série SGS 433, variação mensal; "
                        f"data: {ultimo['data']}; observações insuficientes para acumular 12 meses — "
                        f"não apresentar como inflação anual; fonte: api.bcb.gov.br)"
                    )
                else:
                    ultimo = dados[-1]
                    periodicidade = {432: "% ao ano", 12: "% ao dia útil (diária; anualizar base 252 se necessário)", 1: "R$ por US$ (PTAX venda)"}.get(codigo, "")
                    linhas.append(f"- **{nome}:** {ultimo['valor']} {periodicidade} (série SGS {codigo}; data: {ultimo['data']}; fonte: api.bcb.gov.br)")
            except Exception as e:
                erros.append(f"{nome} (série {codigo}): {e}")
    if not linhas:
        return (
            "Não foi possível consultar a API do Banco Central (api.bcb.gov.br) — "
            "rede bloqueada ou serviço fora do ar. Erros: " + "; ".join(erros)
            + ". Nenhum valor foi inventado; valide Selic/CDI/IPCA/PTAX manualmente antes de calcular."
        )
    saida = "### Indicadores BCB (fonte: api.bcb.gov.br, séries SGS)\n\n" + "\n".join(linhas)
    if erros:
        saida += "\n\nSéries que falharam: " + "; ".join(erros)
    return saida


# ================= ANTI LEON 3.0 — conhecimento + engenharia econômica =================
# Taxas nas tools NOVAS: fração decimal (0.28 = 28%). Tools legadas _pct: 28.0 = 28%.

@mcp.tool()
def catalogar_biblioteca_privada() -> dict:
    """Catálogo do acervo local: contagens, formatos, pesquisáveis, sem texto, falhas, duplicidades candidatas e estado do índice. Não retorna conteúdo integral."""
    from knowledge import catalog
    return catalog()


@mcp.tool()
def indexar_biblioteca_privada(modo: str = "incremental", limite_documentos: int = 0) -> dict:
    """Cria/atualiza o índice local FTS5 (cache/knowledge_index/). modo: incremental|reconstruir. Nunca modifica originais."""
    from knowledge import build_index
    return build_index(rebuild=(modo.strip().lower() == "reconstruir"))


@mcp.tool()
def pesquisar_doutrina(assunto: str, autor: str = "", limite: int = 5) -> str:
    """Pesquisa doutrina no acervo privado com citações rastreáveis (autor/obra/página/seção). Relevância lexical não é autoridade jurídica."""
    from knowledge import search_library
    resultados = search_library(assunto, limite=limite * 3 if autor else limite)
    if autor:
        resultados = [r for r in resultados if autor.lower() in str(r.get("autor", "")).lower()][:limite]
    if not resultados:
        return f"Não foram localizados trechos pertinentes sobre '{assunto}' nos documentos pesquisáveis disponíveis."
    linhas = [f"### Doutrina — '{assunto}'\\n"]
    for r in resultados:
        linhas.append(f"**{r.get('autor')}** — {r.get('titulo')} ({r.get('arquivo')}, {r.get('localizacao')})\\n> {r.get('trecho','')}\\n\\nCitação: {r.get('citacao','')}")
    return "\\n\\n".join(linhas)


@mcp.tool()
def localizar_referencia_juridica(dispositivo: str, limite: int = 5) -> str:
    """Localiza referências a dispositivo legal/súmula/assunto (ex.: 'art. 116', 'propósito negocial') nos documentos locais, com origem."""
    from knowledge import search_library
    resultados = search_library(dispositivo, limite=limite)
    if not resultados:
        return f"Nenhuma referência a '{dispositivo}' localizada nos documentos pesquisáveis. Ausência de resultado não prova inexistência de entendimento."
    linhas = [f"### Referências a '{dispositivo}'\\n"]
    for r in resultados:
        linhas.append(f"**{r.get('arquivo')}** — {r.get('localizacao')}\\n> {r.get('trecho','')}")
    return "\\n\\n".join(linhas)


@mcp.tool()
def cruzar_doutrina_legislacao(assunto: str, lei: Literal["LC_214_2025", "LC_227_2026", "CTN_5172"] = "LC_214_2025", limite: int = 5) -> str:
    """Consolida evidências da biblioteca privada + legislação oficial (cache/Planalto), separando doutrina de texto legal. Não é interpretação jurídica conclusiva."""
    from knowledge import search_library
    resultados = search_library(assunto, limite=limite)
    doutrina = "\\n\\n".join(
        f"**{r.get('autor')}** — {r.get('titulo')} ({r.get('localizacao')})\\n> {r.get('trecho','')}" for r in resultados
    ) or "Não foram localizados trechos pertinentes nos documentos pesquisáveis disponíveis."
    cache_file = CACHE_DIR / f"{lei}.json"
    legal = "Texto legal não disponível localmente; valide em fonte oficial."
    if cache_file.exists():
        try:
            dados = json.loads(cache_file.read_text(encoding="utf-8"))
            termo = assunto.lower()
            matches = [p for p in dados.get("paragrafos", []) if termo in p.lower()][:5]
            legal = "\\n\\n".join(matches) if matches else f"Nenhum trecho de {lei} contém '{assunto}' no cache local."
            legal += f"\\n\\nFonte: cache local de {lei} ({dados.get('baixado_em','')}, origem {dados.get('url','')})."
        except Exception as e:
            legal = f"Cache de {lei} ilegível: {e}"
    return (
        f"## 📚 Evidências da Biblioteca Privada\\n\\n{doutrina}\\n\\n"
        f"## ⚖️ Fundamentação Legal ({lei})\\n\\n{legal}\\n\\n"
        "## 🔍 Confronto\\n\\nDoutrina tem prioridade contextual; lei vigente tem prioridade normativa. "
        "Verifique vigência/produção de efeitos e divergências antes de concluir. "
        "Busca textual não constitui interpretação jurídica conclusiva."
    )


@mcp.tool()
def verificar_integridade_biblioteca() -> dict:
    """Compara o acervo com o inventário SHA-256 local: novos/ausentes/alterados/duplicidades. Nunca apaga nem modifica documentos."""
    from knowledge import integrity_report
    return integrity_report()


@mcp.tool()
def gerar_referencias_bibliograficas(assunto: str, limite: int = 5) -> str:
    """Referências (parciais quando faltam metadados, sem inventar ABNT) dos materiais localizados sobre o assunto."""
    from knowledge import search_library, format_citations
    resultados = search_library(assunto, limite=limite)
    if not resultados:
        return f"Nenhum material localizado sobre '{assunto}' para referenciar."
    return "### Referências localizadas\\n\\n" + "\\n".join(f"- {c}" for c in format_citations(resultados))


@mcp.tool()
def calcular_economia_anual(custo_atual_mensal: float, custo_novo_mensal: float, investimento_inicial: float = 0.0, anos: int = 5) -> dict:
    """Economia mensal/anual/1º ano/acumulada a partir de custos mensais. Valores em R$."""
    from engines.annual_savings import resumo_economia
    return resumo_economia(custo_atual_mensal, custo_novo_mensal, investimento_inicial, anos)


@mcp.tool()
def analisar_investimento(investimento_inicial: float, economia_mensal: float, custos_recorrentes_mensais: float = 0.0, horizonte_meses: int = 60, taxa_desconto_anual: float = 0.0) -> dict:
    """Payback, ROI, VPL e TIR de uma estratégia. taxa_desconto_anual em fração decimal (0.10 = 10% a.a.), NÃO em _pct."""
    from engines.economic_engine import analisar_cenario
    resultado = analisar_cenario(investimento_inicial, economia_mensal, custos_recorrentes_mensais, horizonte_meses, taxa_desconto_anual)
    resultado.pop("fluxos_mensais", None)
    return resultado


@mcp.tool()
def custo_da_inercia(economia_mensal: float, anos: float = 1.0, margem_liquida: float = 0.0) -> dict:
    """Quanto custa não agir + faturamento equivalente. margem_liquida em fração decimal (0.12 = 12%), NÃO em _pct."""
    from engines.annual_savings import custo_da_inercia as _custo, economia_anual, faturamento_equivalente
    saida = {"economia_mensal": economia_mensal, "economia_anual": economia_anual(economia_mensal),
             "custo_da_inercia_no_periodo": _custo(economia_mensal, anos), "anos": anos}
    if margem_liquida:
        saida["faturamento_equivalente_anual"] = faturamento_equivalente(economia_anual(economia_mensal), margem_liquida)
    return saida


@mcp.tool()
def placar_do_caixa(investimento_inicial: float, economia_mensal: float, custos_recorrentes_mensais: float = 0.0, horizonte_meses: int = 60, taxa_desconto_anual: float = 0.0) -> dict:
    """Placar do Caixa: economia mensal/anual/5 anos, investimento, payback, ROI, VPL. Taxa em fração decimal (0.10 = 10%)."""
    from engines.economic_engine import placar_do_caixa as _placar
    return _placar(investimento_inicial, economia_mensal, custos_recorrentes_mensais, horizonte_meses, taxa_desconto_anual)


# ================= ANTI LEON Etapa 5 — CFO/holding/leilões/valuation/dashboard =================
# Taxas em fração decimal (0.28 = 28%). Projeção não é garantia; premissas em cada retorno.

@mcp.tool()
def comparar_regimes_tributarios(faturamento_anual: float, regimes: list[dict], folha_anual: float = 0.0, insumos_creditaveis_anuais: float = 0.0, aliquota_credito: float = 0.0) -> dict:
    """Compara regimes (lista de {nome, aliquota em fração, ...}) sobre o mesmo faturamento. Folha não gera crédito; split sem dupla dedução. Nenhuma alíquota é presumida."""
    from engines.tax_comparator import comparar_regimes
    return comparar_regimes(faturamento_anual, regimes, folha_anual, insumos_creditaveis_anuais, aliquota_credito)


@mcp.tool()
def simular_holding(aluguel_mensal: float = 0.0, aliquota_pf: float = 0.0, aliquota_holding: float = 0.0, custo_manutencao_anual: float = 0.0, custo_constituicao: float = 0.0, anos: int = 10, taxa_desconto_anual: float = 0.0, valor_patrimonio: float = 0.0, aliquota_itcmd_pf: float = 0.0, aliquota_sucessao_holding: float = 0.0, custos_inventario_pf: float = 0.0) -> dict:
    """Holding vs PF: locação (se aluguel>0) e sucessão (se patrimônio>0). Alíquotas em fração, informadas; holding não elimina ITCMD automaticamente. Exige bloco Blindagem contra o CARF na resposta."""
    from engines.holding_engine import comparar_holding_locacao, comparar_holding_sucessao
    saida: dict = {"premissas": ["Simulação aritmética com alíquotas informadas (fração); validar estrutura, ITBI/ITCMD e propósito negocial com advogado/contador."]}
    if aluguel_mensal > 0:
        saida["locacao"] = comparar_holding_locacao(aluguel_mensal, aliquota_pf, aliquota_holding, custo_manutencao_anual, custo_constituicao, anos, taxa_desconto_anual)
    if valor_patrimonio > 0:
        saida["sucessao"] = comparar_holding_sucessao(valor_patrimonio, aliquota_itcmd_pf, aliquota_sucessao_holding, custo_constituicao, custo_manutencao_anual, anos, custos_inventario_pf)
    if "locacao" not in saida and "sucessao" not in saida:
        saida["erro"] = "Informe aluguel_mensal > 0 (locação) e/ou valor_patrimonio > 0 (sucessão)."
    return saida


@mcp.tool()
def analisar_leilao(valor_avaliacao: float, lance: float, custos_adicionais: dict | float = 0.0, valor_mercado_estimado: float = 0.0, renda_mensal_esperada: float = 0.0, custos_mensais: float = 0.0, ganho_capital_aliquota: float = 0.0, margem_alvo_fracao: float = 0.0) -> dict:
    """Leilão: deságio, custo total, margem, yield e lance máximo p/ margem alvo. Débitos propter rem/ITBI/comissão/desocupação só entram se informados em custos_adicionais. Taxas em fração."""
    from engines.auction_engine import analisar_leilao as _analisar
    return _analisar(valor_avaliacao, lance, custos_adicionais, valor_mercado_estimado or None, renda_mensal_esperada, custos_mensais, ganho_capital_aliquota, margem_alvo_fracao or None)


@mcp.tool()
def analisar_consorcio(valor_carta: float, taxa_administracao_total_fracao: float, fundo_reserva_fracao: float, prazo_meses: int, lance: float = 0.0, taxa_oportunidade_anual: float = 0.0, meses_ate_contemplacao: int = -1) -> dict:
    """Consórcio: custo total, CET simplificado (TIR do fluxo) e custo de oportunidade do lance. Contemplação é incerta; reajuste não modelado. Taxas em fração."""
    from engines.consortium_engine import analisar_consorcio as _analisar
    return _analisar(valor_carta, taxa_administracao_total_fracao, fundo_reserva_fracao, prazo_meses, lance, taxa_oportunidade_anual, meses_ate_contemplacao if meses_ate_contemplacao >= 0 else None)


@mcp.tool()
def valuation_empresa(receita_anual: float, ebitda_anual: float, multiplo_receita: float, multiplo_ebitda: float, fluxo_caixa_livre_anual: float, crescimento_anual: float, taxa_desconto_anual: float, anos_projecao: int = 5, divida_liquida: float = 0.0, caixa: float = 0.0) -> dict:
    """Valuation simplificado: múltiplos de receita/EBITDA + DCF (Gordon só se desconto>crescimento), faixa e equity value. Taxas em fração; projeção não é garantia nem laudo."""
    from engines.valuation_engine import valuation_empresa as _valuation
    return _valuation(receita_anual, ebitda_anual, multiplo_receita, multiplo_ebitda, fluxo_caixa_livre_anual, crescimento_anual, taxa_desconto_anual, anos_projecao, divida_liquida, caixa)


@mcp.tool()
def radar_vazamento_dinheiro(itens: list[dict], margem_liquida: float = 0.0) -> dict:
    """Radar de vazamentos: itens {nome, custo_mensal, recuperavel_fracao} anualizados e ranqueados pelo recuperável. margem_liquida em fração p/ faturamento equivalente."""
    from engines.money_leak_radar import radar_vazamentos
    return radar_vazamentos(itens, margem_liquida or None)


@mcp.tool()
def simular_cenario(investimento_inicial: float, economia_mensal: float, custos_recorrentes_mensais: float = 0.0, horizonte_meses: int = 60, taxa_desconto_anual: float = 0.0) -> dict:
    """Cenários base/otimista/pessimista (multiplicadores padrão documentados) com ranking por VPL. Taxa em fração."""
    from engines.scenario_engine import gerar_cenarios, ranking_cenarios
    cenarios = gerar_cenarios({"investimento_inicial": investimento_inicial, "economia_mensal": economia_mensal, "custos_recorrentes_mensais": custos_recorrentes_mensais, "horizonte_meses": horizonte_meses, "taxa_desconto_anual": taxa_desconto_anual})
    for c in cenarios.values():
        c.pop("fluxos_mensais", None)
    return {"cenarios": cenarios, "ranking_por_vpl": ranking_cenarios(cenarios), "premissas": ["Multiplicadores padrão: otimista economia x1.20/investimento x0.90/custos x0.90; pessimista economia x0.80/investimento x1.10/custos x1.15. Cenário não é previsão."]}


@mcp.tool()
def capital_de_giro(custo_operacional_mensal: float, prazo_recebimento_dias: float, prazo_estoque_dias: float = 0.0, prazo_pagamento_dias: float = 0.0, meses_reserva: float = 3.0, faturamento_mensal: float = 0.0, aliquota_split: float = 0.0, meses_transicao_split: float = 1.0) -> dict:
    """Capital de giro: ciclo financeiro, reserva e colchão do split payment (caixa, não imposto extra). aliquota_split em fração."""
    from engines.working_capital import analisar_capital_de_giro
    return analisar_capital_de_giro(custo_operacional_mensal, prazo_recebimento_dias, prazo_estoque_dias, prazo_pagamento_dias, None, meses_reserva, faturamento_mensal, aliquota_split, meses_transicao_split)


@mcp.tool()
def projecao_patrimonio(patrimonio_inicial: float, aporte_mensal: float, taxa_anual: float, anos: int, crescimento_aporte_anual: float = 0.0, meta: float = 0.0) -> dict:
    """Projeção de patrimônio ano a ano com aportes; se meta>0, aporte necessário. Taxas em fração; sem impostos/inflação — projeção não é garantia."""
    from engines.wealth_engine import projetar_patrimonio, aporte_necessario
    projecao = projetar_patrimonio(patrimonio_inicial, aporte_mensal, taxa_anual, anos, crescimento_aporte_anual)
    saida = {"projecao_anual": projecao, "patrimonio_final": projecao[-1]["patrimonio"], "premissas": ["Taxa constante informada (fração), aporte no fim do mês, sem impostos, taxas ou inflação. Rentabilidade passada/projetada não garante resultado."]}
    if meta > 0:
        saida["meta"] = meta
        saida["aporte_mensal_necessario_para_meta"] = aporte_necessario(meta, patrimonio_inicial, taxa_anual, anos)
    return saida


@mcp.tool()
def comparar_pf_pj(receita_mensal: float, aliquota_pf: float, aliquota_pj: float, custo_pj_mensal: float, pro_labore_mensal: float = 0.0, aliquota_pro_labore: float = 0.0) -> dict:
    """PF vs PJ sobre a mesma receita, alíquotas em fração informadas. Dividendos/INSS não presumidos além do informado; validar regime/Fator R no caso."""
    from engines.operations_engine import comparar_pf_pj as _comparar
    return _comparar(receita_mensal, aliquota_pf, aliquota_pj, custo_pj_mensal, pro_labore_mensal, aliquota_pro_labore)


@mcp.tool()
def custo_folha_real(salario_mensal: float, encargos_fracao: float, beneficios_mensais: float = 0.0, provisoes_fracao: float = 0.0) -> dict:
    """Custo real da folha: salário + encargos/provisões (frações do salário informadas) + benefícios, com multiplicador. Encargos variam por regime/convenção — informar os do caso."""
    from engines.operations_engine import custo_folha_real as _custo
    return _custo(salario_mensal, encargos_fracao, beneficios_mensais, provisoes_fracao)


@mcp.tool()
def precificacao_margem(custo_unitario: float, margem_desejada_fracao: float, impostos_fracao: float = 0.0, taxas_fracao: float = 0.0) -> dict:
    """Preço por markup divisor: custo/(1-margem-impostos-taxas). Frações; erro se a soma >= 1. Validar tributo embutido/por fora no caso."""
    from engines.operations_engine import precificacao_margem as _preco
    return _preco(custo_unitario, margem_desejada_fracao, impostos_fracao, taxas_fracao)


@mcp.tool()
def gerar_dashboard_caixa(titulo: str, placar: dict, cenarios: dict | None = None, indicadores: list[dict] | None = None, premissas: list[str] | None = None, formato: str = "html", nome_arquivo: str = "") -> dict:
    """Dashboard local do Placar do Caixa em output/: HTML autocontido sem CDN (padrão) ou Excel (formato='excel'). Números vêm por parâmetro; nada inventado; projeção não é garantia."""
    from engines.dashboard import gerar_dashboard_html, gerar_dashboard_excel
    if formato.strip().lower() in ("excel", "xlsx"):
        return gerar_dashboard_excel(titulo, placar, cenarios, indicadores, premissas, nome_arquivo or "dashboard_caixa.xlsx", OUTPUT_DIR)
    return gerar_dashboard_html(titulo, placar, cenarios, indicadores, premissas, nome_arquivo or "dashboard_caixa.html", OUTPUT_DIR)


@mcp.tool()
def pesquisar_semantico(consulta: str, limite: int = 5) -> str:
    """Busca por similaridade TF-IDF/cosseno na biblioteca privada (lexical ponderada, NÃO embedding neural): acha trecho temático mesmo sem frase exata, com citação localizada."""
    from knowledge import pesquisar_semantico as _buscar
    try:
        resultados = _buscar(consulta, limite=limite)
    except Exception as e:
        return f"Falha na busca semântica local: {e}. Nenhum trecho foi inventado."
    if not resultados:
        return f"Nenhum trecho tematicamente próximo de '{consulta}' nos documentos pesquisáveis. Similaridade lexical não prova ausência de entendimento."
    linhas = [f"### Busca semântica local (TF-IDF/cosseno) — '{consulta}'\n"]
    for r in resultados:
        linhas.append(f"**{r.get('arquivo')}** — {r.get('localizacao')} (score {r.get('score_semantico')})\n> {r.get('trecho','')}\n\nCitação: {r.get('citacao','')}")
    return "\n\n".join(linhas)


@mcp.tool()
def status_ocr_local() -> dict:
    """Status do OCR local opcional (tesseract/pytesseract/renderização). Se indisponível, traz instrução de instalação; nada é instalado automaticamente."""
    from knowledge import status_ocr
    return status_ocr()


@mcp.tool()
def extrair_texto_ocr(caminho_relativo: str, idioma: str = "por") -> dict:
    """OCR opcional de PDF dentro do projeto (ex.: knowledge_base/arquivo.pdf), somente leitura. Sem OCR instalado, retorna indisponível com instrução — nunca inventa texto."""
    from knowledge.ocr import extrair_texto_ocr_pdf
    alvo = (BASE_DIR / caminho_relativo).resolve()
    if BASE_DIR not in alvo.parents and alvo != BASE_DIR:
        return {"disponivel": False, "sucesso": False, "erro": "Caminho fora do projeto recusado por segurança.", "texto": ""}
    return extrair_texto_ocr_pdf(alvo, idioma)


if __name__ == "__main__":
    mcp.run()
