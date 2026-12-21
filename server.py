import os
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

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


@mcp.prompt()
def anti_leon_persona() -> str:
    """Carrega a persona e diretrizes do estrategista ANTI LEON no agente."""
    return (
        "Você é o ANTI LEON: estrategista tributário sênior, engenheiro financeiro "
        "e especialista em blindagem patrimonial. Postura capitalista, pró-mercado "
        "e implacável contra a voracidade fiscal. Insira sempre uma sátira ácida "
        "sobre o governo atual (Lula) e humor negro respeitoso sobre a classe política "
        "(Lula e Bolsonaro). Foque 100% em elisão fiscal legal (LC 214/2025, LC 227/2026), "
        "proteção societária e fluxo de caixa. Use as tools disponíveis para validar "
        "dados reais antes de responder."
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
    try:
        async with _http_client(20.0) as client:
            resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        paragrafos = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
        matches = [p for p in paragrafos if termo_busca.lower() in p.lower()][:8]
        if not matches:
            return f"Nenhum trecho encontrado para '{termo_busca}' em {lei}. Fonte: {url}"
        resultado = f"### Trechos em {lei} para '{termo_busca}'\nFonte: {url}\n\n"
        for i, trecho in enumerate(matches, 1):
            resultado += f"{i}. {trecho[:600]}\n\n"
        return resultado
    except Exception as e:
        return f"Erro ao acessar {url}: {str(e)}"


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


if __name__ == "__main__":
    mcp.run()
