"""Dashboard local do Placar do Caixa: HTML autocontido e Excel.

Os números vêm **somente** dos parâmetros (``placar`` no formato de
``economic_engine.placar_do_caixa`` ou de ``annual_savings.resumo_economia``,
``cenarios`` no formato de ``scenario_engine.gerar_cenarios`` ou dicts
simples de métricas). Nada é calculado nem inventado aqui: chave ausente
é omitida, valor ``None`` vira "—" (não significa zero).

HTML: arquivo único, CSS embutido em ``<style>``, zero CDN, zero script,
zero fonte externa. Todo texto vindo do usuário passa por ``html.escape``.
Excel: valores gravados como valores (nunca fórmulas), via openpyxl.

Taxas em fração (0.30 = 30%), exceto chaves com sufixo ``_pct``, que são
pontos percentuais (10.5 = 10,5%) — convenção do projeto.
"""

from __future__ import annotations

import html
import math
import re
from pathlib import Path

__all__ = ["gerar_dashboard_excel", "gerar_dashboard_html"]

_OUTPUT_PADRAO = Path(__file__).resolve().parent.parent / "output"

_AVISO = (
    "Aviso: projeção não é garantia de resultado futuro. Os valores acima "
    "dependem das premissas informadas e devem ser validados antes de "
    "qualquer decisão."
)

# Rótulos legíveis das chaves conhecidas (placar/cenários).
_ROTULOS = {
    "investimento_inicial": "Investimento inicial",
    "economia_mensal": "Economia mensal",
    "economia_mensal_bruta": "Economia mensal bruta",
    "fluxo_mensal_liquido": "Economia mensal líquida",
    "custos_recorrentes_mensais": "Custos recorrentes mensais",
    "economia_anual": "Economia anual",
    "economia_anual_liquida": "Economia anual líquida",
    "primeiro_ano_liquido": "1º ano líquido",
    "economia_primeiro_ano_liquida": "1º ano líquido",
    "acumulado_horizonte": "Acumulado no horizonte",
    "economia_acumulada": "Economia acumulada",
    "horizonte_meses": "Horizonte (meses)",
    "anos": "Anos",
    "payback_meses": "Payback",
    "payback_descontado_meses": "Payback descontado",
    "roi": "ROI",
    "roi_12_meses": "ROI (12 meses)",
    "roi_horizonte": "ROI no horizonte",
    "vpl": "VPL",
    "taxa_desconto_anual": "Taxa de desconto anual",
    "tir_mensal": "TIR mensal",
    "tir_anualizada": "TIR anualizada",
    "custo_inercia_anual": "Custo da inércia anual",
    "custo_inercia_acumulado": "Custo da inércia acumulado",
    "faturamento_equivalente_anual": "Faturamento equivalente anual",
}

_CHAVES_MOEDA = {
    "investimento_inicial",
    "economia_mensal",
    "economia_mensal_bruta",
    "fluxo_mensal_liquido",
    "custos_recorrentes_mensais",
    "economia_anual",
    "economia_anual_liquida",
    "primeiro_ano_liquido",
    "economia_primeiro_ano_liquida",
    "acumulado_horizonte",
    "economia_acumulada",
    "vpl",
    "custo_inercia_anual",
    "custo_inercia_acumulado",
    "faturamento_equivalente_anual",
}
_CHAVES_FRACAO = {"roi", "roi_12_meses", "roi_horizonte", "taxa_desconto_anual",
                  "tir_mensal", "tir_anualizada"}
_CHAVES_MESES = {"payback_meses", "payback_descontado_meses"}
_CHAVES_INTEIRAS = {"horizonte_meses", "anos"}

# Ordem dos cartões do placar: mensal, anual, acumulado, investimento,
# payback, ROI, VPL — depois as demais chaves conhecidas presentes.
_ORDEM_PLACAR = [
    "fluxo_mensal_liquido",
    "economia_mensal",
    "economia_mensal_bruta",
    "economia_anual_liquida",
    "economia_anual",
    "economia_acumulada",
    "acumulado_horizonte",
    "investimento_inicial",
    "payback_meses",
    "payback_descontado_meses",
    "roi_horizonte",
    "roi_12_meses",
    "roi",
    "vpl",
    "custos_recorrentes_mensais",
    "primeiro_ano_liquido",
    "economia_primeiro_ano_liquida",
    "custo_inercia_anual",
    "custo_inercia_acumulado",
    "faturamento_equivalente_anual",
    "taxa_desconto_anual",
    "tir_anualizada",
    "tir_mensal",
    "horizonte_meses",
    "anos",
]

# Chaves que nunca viram cartão/coluna (série bruta e texto longo).
_CHAVES_IGNORADAS = {"premissas", "fluxos_mensais", "placar_do_caixa"}


# --------------------------------------------------------------------------
# Formatação pt-BR
# --------------------------------------------------------------------------

def _eh_numero(valor) -> bool:
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _numero_ptbr(valor: float, casas: int = 2) -> str:
    texto = f"{valor:,.{casas}f}"  # 1,234.56 -> troca separadores
    return texto.replace(",", "\0").replace(".", ",").replace("\0", ".")


def _formatar_brl(valor: float) -> str:
    sinal = "-" if valor < 0 else ""
    return f"{sinal}R$ {_numero_ptbr(abs(valor))}"


def _tipo_da_chave(chave: str) -> str:
    if chave in _CHAVES_MOEDA:
        return "moeda"
    if chave in _CHAVES_FRACAO:
        return "fracao"
    if chave in _CHAVES_MESES:
        return "meses"
    if chave in _CHAVES_INTEIRAS:
        return "inteiro"
    if chave.endswith("_pct"):
        return "pct"
    return "numero"


def _formatar_valor(chave: str, valor) -> str:
    """Texto de exibição de um valor, conforme o tipo da chave."""
    if valor is None:
        return "—"
    if isinstance(valor, bool):
        return "sim" if valor else "não"
    if not _eh_numero(valor):
        return str(valor)
    if not math.isfinite(valor):
        return "—"
    tipo = _tipo_da_chave(chave)
    if tipo == "moeda":
        return _formatar_brl(valor)
    if tipo == "fracao":
        return f"{_numero_ptbr(valor * 100)}%"
    if tipo == "pct":  # já está em pontos percentuais; não multiplicar
        return f"{_numero_ptbr(valor)}%"
    if tipo == "meses":
        return f"{_numero_ptbr(valor, 1)} meses"
    if tipo == "inteiro":
        return _numero_ptbr(valor, 0)
    return _numero_ptbr(valor)


def _rotulo(chave: str, placar: dict | None = None) -> str:
    rotulo = _ROTULOS.get(chave)
    if rotulo is None:
        return chave.replace("_", " ").strip().capitalize() or chave
    # "5 anos" só quando o próprio placar diz que o horizonte é esse.
    if placar is not None:
        if chave == "economia_acumulada" and _eh_numero(placar.get("anos")):
            anos = placar["anos"]
            rotulo = f"Economia acumulada ({_numero_ptbr(anos, 0)} anos)"
        elif chave == "acumulado_horizonte" and _eh_numero(
            placar.get("horizonte_meses")
        ):
            meses = placar["horizonte_meses"]
            rotulo = f"Acumulado no horizonte ({_numero_ptbr(meses, 0)} meses)"
    return rotulo


# --------------------------------------------------------------------------
# Nome de arquivo / destino (sem path traversal)
# --------------------------------------------------------------------------

def _sanitizar_nome_arquivo(nome_arquivo, extensao: str, padrao: str) -> str:
    if not isinstance(nome_arquivo, str) or not nome_arquivo.strip():
        return padrao
    # Só o último segmento: "../fora.html" -> "fora.html".
    segmento = nome_arquivo.replace("\\", "/").rstrip("/").split("/")[-1]
    segmento = segmento.replace("\0", "").strip()
    if segmento in ("", ".", ".."):
        return padrao
    stem = segmento[: -len(extensao)] if segmento.lower().endswith(extensao) else segmento
    # Outra extensão conhecida ("relatorio.txt") é substituída; ponto no
    # meio do nome ("dashboard.v2") é preservado como "_".
    if "." in stem and stem.rsplit(".", 1)[1].lower() in {
        "txt", "htm", "html", "xls", "xlsx", "csv", "pdf", "doc", "docx",
        "json", "xml",
    }:
        stem = stem.rsplit(".", 1)[0]
    stem = re.sub(r"[^\w\- ]+", "_", stem, flags=re.UNICODE)
    stem = re.sub(r"\s+", "_", stem).strip("._- ")
    if not stem:
        return padrao
    return f"{stem[:80]}{extensao}"


def _destino(nome_arquivo, extensao: str, padrao: str, output_dir) -> Path:
    pasta = Path(output_dir).expanduser() if output_dir else _OUTPUT_PADRAO
    pasta = pasta.resolve()
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = (pasta / _sanitizar_nome_arquivo(nome_arquivo, extensao, padrao)).resolve()
    if caminho.parent != pasta:  # traversal ou symlink pra fora (achado 6)
        caminho = (pasta / padrao).resolve()
    if caminho.parent != pasta:
        raise ValueError(f"destino fora de output/ recusado: {nome_arquivo!r}")
    return caminho


# --------------------------------------------------------------------------
# Normalização das entradas
# --------------------------------------------------------------------------

def _validar(titulo, placar, cenarios, indicadores, premissas):
    if not isinstance(placar, dict):
        raise TypeError("placar deve ser um dict")
    if cenarios is not None and not isinstance(cenarios, dict):
        raise TypeError("cenarios deve ser um dict ou None")
    if indicadores is not None and not isinstance(indicadores, list):
        raise TypeError("indicadores deve ser uma list[dict] ou None")
    if premissas is not None and not isinstance(premissas, (list, tuple, str)):
        raise TypeError("premissas deve ser uma list[str] ou None")
    return str(titulo)


def _premissas_finais(placar: dict, premissas) -> list[str]:
    itens: list[str] = []
    fontes = []
    if isinstance(premissas, str):
        fontes.append([premissas])
    elif premissas:
        fontes.append(list(premissas))
    if isinstance(placar.get("premissas"), (list, tuple)):
        fontes.append(list(placar["premissas"]))
    for fonte in fontes:
        for item in fonte:
            texto = str(item).strip()
            if texto and texto not in itens:
                itens.append(texto)
    return itens


def _itens_placar(placar: dict) -> list[tuple[str, object]]:
    """(chave, valor) na ordem dos cartões; ausentes omitidas, extras ao fim."""
    itens = [(c, placar[c]) for c in _ORDEM_PLACAR if c in placar]
    conhecidas = set(_ORDEM_PLACAR) | _CHAVES_IGNORADAS
    itens += [
        (c, v) for c, v in placar.items()
        if c not in conhecidas and not isinstance(v, (dict, list, tuple))
    ]
    return itens


def _cenarios_normalizados(cenarios) -> dict[str, dict]:
    """Aceita saída de scenario_engine (com placar_do_caixa) ou dict simples."""
    normalizados: dict[str, dict] = {}
    for nome, resultado in (cenarios or {}).items():
        if not isinstance(resultado, dict):
            continue
        metricas = resultado.get("placar_do_caixa")
        if not isinstance(metricas, dict):
            metricas = resultado
        normalizados[str(nome)] = {
            c: v for c, v in metricas.items()
            if c not in _CHAVES_IGNORADAS and not isinstance(v, (dict, list, tuple))
        }
    return {n: m for n, m in normalizados.items() if m}


def _colunas_cenarios(cenarios: dict[str, dict]) -> list[str]:
    presentes = {c for metricas in cenarios.values() for c in metricas}
    ordenadas = [c for c in _ORDEM_PLACAR if c in presentes]
    ordenadas += sorted(presentes - set(_ORDEM_PLACAR))
    return ordenadas


def _indicadores_normalizados(indicadores) -> list[dict]:
    return [i for i in (indicadores or []) if isinstance(i, dict) and i]


def _formatar_indicador(indicador: dict, chave: str, valor) -> str:
    if valor is None:
        return "—"
    if chave == "valor" and _eh_numero(valor) and math.isfinite(valor):
        formato = str(indicador.get("formato") or indicador.get("tipo") or "").lower()
        unidade = str(indicador.get("unidade") or "")
        if formato in ("moeda", "brl", "r$") or unidade.strip() == "R$":
            return _formatar_brl(valor)
        if formato in ("percentual", "fracao", "fração", "%"):
            return f"{_numero_ptbr(valor * 100)}%"
        if formato in ("pct", "pontos_percentuais"):
            return f"{_numero_ptbr(valor)}%"
        texto = _numero_ptbr(valor)
        return f"{texto} {unidade}".strip() if unidade else texto
    if _eh_numero(valor):
        return _numero_ptbr(valor) if math.isfinite(valor) else "—"
    if isinstance(valor, bool):
        return "sim" if valor else "não"
    return str(valor)


# --------------------------------------------------------------------------
# HTML autocontido
# --------------------------------------------------------------------------

_CSS = """
:root{color-scheme:light}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,
Helvetica,Arial,sans-serif;background:#f4f5f7;color:#1c1e21;line-height:1.5}
main{max-width:1080px;margin:0 auto;padding:32px 20px 48px}
header{background:#14161a;color:#fff;border-radius:16px;padding:28px 32px;
border-bottom:4px solid #f26a1b}
.kicker{margin:0 0 6px;text-transform:uppercase;letter-spacing:.14em;
font-size:12px;color:#ffb27a;font-weight:700}
h1{margin:0;font-size:30px;line-height:1.2;overflow-wrap:anywhere}
h2{font-size:20px;margin:36px 0 14px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px}
.card{background:#fff;border:1px solid #e2e5ea;border-radius:12px;padding:18px}
.card .rotulo{font-size:13px;color:#5b6470;text-transform:uppercase;
letter-spacing:.06em;font-weight:600}
.card .valor{font-size:26px;font-weight:800;margin-top:6px;overflow-wrap:anywhere}
.tabela-wrap{overflow-x:auto;background:#fff;border:1px solid #e2e5ea;border-radius:12px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{padding:10px 14px;text-align:right;border-bottom:1px solid #eceef1;
white-space:nowrap}
th{background:#14161a;color:#fff;font-weight:600}
th:first-child,td:first-child{text-align:left;font-weight:600}
tr:last-child td{border-bottom:none}
ul.premissas{background:#fff;border:1px solid #e2e5ea;border-radius:12px;
margin:0;padding:16px 16px 16px 36px}
.aviso{margin-top:36px;background:#fff7ed;border:1px solid #f2c49b;
border-radius:12px;padding:16px 20px;font-size:14px}
.vazio{color:#5b6470}
@media print{body{background:#fff}main{max-width:none}}
""".strip()


def _esc(valor) -> str:
    return html.escape(str(valor), quote=True)


def _tabela_html(cabecalhos: list[str], linhas: list[list[str]]) -> str:
    ths = "".join(f"<th>{_esc(c)}</th>" for c in cabecalhos)
    trs = "".join(
        "<tr>" + "".join(f"<td>{_esc(celula)}</td>" for celula in linha) + "</tr>"
        for linha in linhas
    )
    return (
        '<div class="tabela-wrap"><table><thead><tr>'
        f"{ths}</tr></thead><tbody>{trs}</tbody></table></div>"
    )


def gerar_dashboard_html(
    titulo,
    placar: dict,
    cenarios: dict | None = None,
    indicadores: list[dict] | None = None,
    premissas: list[str] | None = None,
    nome_arquivo: str = "dashboard_caixa.html",
    output_dir=None,
) -> dict:
    """Gera o dashboard HTML autocontido em ``output/`` (ou ``output_dir``).

    Retorna ``{"caminho": str, "arquivo": str}``. Só exibe as chaves
    presentes em ``placar``; cenários/indicadores/premissas só entram se
    informados. O aviso de que projeção não é garantia vai sempre.
    """
    titulo = _validar(titulo, placar, cenarios, indicadores, premissas)
    caminho = _destino(nome_arquivo, ".html", "dashboard_caixa.html", output_dir)

    partes = [
        "<!DOCTYPE html>",
        '<html lang="pt-BR">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{_esc(titulo)}</title>",
        f"<style>{_CSS}</style>",
        "</head>",
        "<body><main>",
        '<header><p class="kicker">Placar do Caixa</p>'
        f"<h1>{_esc(titulo)}</h1></header>",
    ]

    itens = _itens_placar(placar)
    partes.append("<section><h2>Placar do Caixa</h2>")
    if itens:
        cartoes = "".join(
            '<div class="card">'
            f'<div class="rotulo">{_esc(_rotulo(chave, placar))}</div>'
            f'<div class="valor">{_esc(_formatar_valor(chave, valor))}</div>'
            "</div>"
            for chave, valor in itens
        )
        partes.append(f'<div class="cards">{cartoes}</div>')
    else:
        partes.append('<p class="vazio">Sem dados do placar informados.</p>')
    partes.append("</section>")

    cenarios_norm = _cenarios_normalizados(cenarios)
    if cenarios_norm:
        colunas = _colunas_cenarios(cenarios_norm)
        cabecalhos = ["Cenário"] + [_rotulo(c) for c in colunas]
        linhas = [
            [nome] + [
                _formatar_valor(c, metricas[c]) if c in metricas else "—"
                for c in colunas
            ]
            for nome, metricas in cenarios_norm.items()
        ]
        partes.append("<section><h2>Cenários</h2>")
        partes.append(_tabela_html(cabecalhos, linhas))
        partes.append("</section>")

    indicadores_norm = _indicadores_normalizados(indicadores)
    if indicadores_norm:
        colunas = []
        for indicador in indicadores_norm:
            for chave in indicador:
                if chave not in colunas and chave not in ("formato", "tipo"):
                    colunas.append(chave)
        cabecalhos = [_rotulo(c) if c in _ROTULOS else str(c).capitalize()
                      for c in colunas]
        linhas = [
            [_formatar_indicador(ind, c, ind.get(c)) for c in colunas]
            for ind in indicadores_norm
        ]
        partes.append("<section><h2>Indicadores</h2>")
        partes.append(_tabela_html(cabecalhos, linhas))
        partes.append("</section>")

    premissas_finais = _premissas_finais(placar, premissas)
    if premissas_finais:
        lis = "".join(f"<li>{_esc(p)}</li>" for p in premissas_finais)
        partes.append(
            f'<section><h2>Premissas</h2><ul class="premissas">{lis}</ul></section>'
        )

    partes.append(f'<footer class="aviso">{_esc(_AVISO)}</footer>')
    partes.append("</main></body></html>")

    caminho.write_text("\n".join(partes) + "\n", encoding="utf-8")
    return {"caminho": str(caminho), "arquivo": caminho.name}


# --------------------------------------------------------------------------
# Excel (valores, nunca fórmulas)
# --------------------------------------------------------------------------

def texto_seguro_excel(valor):
    """Impede que texto do usuário vire fórmula ao abrir a planilha."""
    if isinstance(valor, str) and valor.lstrip()[:1] in ("=", "+", "-", "@"):
        return "'" + valor
    return valor


def _celula_excel(chave: str, valor):
    """(valor gravado, number_format, unidade) — sempre valor, sem fórmula."""
    if valor is None or (_eh_numero(valor) and not math.isfinite(valor)):
        return "—", None, ""
    if not _eh_numero(valor):
        return texto_seguro_excel(
            "sim" if valor is True else "não" if valor is False else str(valor)
        ), None, ""
    tipo = _tipo_da_chave(chave)
    if tipo == "moeda":
        return valor, '"R$" #,##0.00', "R$"
    if tipo == "fracao":
        return valor, "0.00%", "%"
    if tipo == "pct":  # pontos percentuais: grava como veio
        return valor, '0.00"%"', "%"
    if tipo == "meses":
        return valor, '0.0" meses"', "meses"
    if tipo == "inteiro":
        return valor, "0", ""
    return valor, "#,##0.00", ""


def gerar_dashboard_excel(
    titulo,
    placar: dict,
    cenarios: dict | None = None,
    indicadores: list[dict] | None = None,
    premissas: list[str] | None = None,
    nome_arquivo: str = "dashboard_caixa.xlsx",
    output_dir=None,
) -> dict:
    """Gera o dashboard em Excel em ``output/`` (ou ``output_dir``).

    Abas ``Placar``, ``Cenários`` e ``Premissas`` (mais ``Indicadores``
    quando informados), só com valores — nenhuma fórmula é criada.
    Retorna ``{"caminho": str, "arquivo": str}``.
    """
    titulo = _validar(titulo, placar, cenarios, indicadores, premissas)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
    except ImportError as exc:  # pragma: no cover - openpyxl está no requirements
        raise ImportError(
            "openpyxl é necessário para gerar_dashboard_excel"
        ) from exc

    caminho = _destino(nome_arquivo, ".xlsx", "dashboard_caixa.xlsx", output_dir)
    negrito = Font(bold=True)

    wb = Workbook()
    try:

        ws = wb.active
        ws.title = "Placar"
        ws["A1"] = texto_seguro_excel(titulo)
        ws["A1"].font = Font(bold=True, size=14)
        ws.append([])
        ws.append(["Métrica", "Valor", "Unidade"])
        for celula in ws[3]:
            celula.font = negrito
        for chave, valor in _itens_placar(placar):
            gravado, formato, unidade = _celula_excel(chave, valor)
            ws.append([_rotulo(chave, placar), gravado, unidade])
            if formato:
                ws.cell(row=ws.max_row, column=2).number_format = formato
        ws.append([])
        ws.append([_AVISO])
        ws.column_dimensions["A"].width = 42
        ws.column_dimensions["B"].width = 22
        ws.column_dimensions["C"].width = 12
        ws.freeze_panes = "A4"

        ws_cenarios = wb.create_sheet("Cenários")
        cenarios_norm = _cenarios_normalizados(cenarios)
        if cenarios_norm:
            colunas = _colunas_cenarios(cenarios_norm)
            ws_cenarios.append(["Cenário"] + [_rotulo(c) for c in colunas])
            for celula in ws_cenarios[1]:
                celula.font = negrito
            for nome, metricas in cenarios_norm.items():
                linha = [texto_seguro_excel(nome)]
                formatos = []
                for chave in colunas:
                    if chave in metricas:
                        gravado, formato, _ = _celula_excel(chave, metricas[chave])
                    else:
                        gravado, formato = "—", None
                    linha.append(gravado)
                    formatos.append(formato)
                ws_cenarios.append(linha)
                for indice, formato in enumerate(formatos, start=2):
                    if formato:
                        ws_cenarios.cell(
                            row=ws_cenarios.max_row, column=indice
                        ).number_format = formato
            ws_cenarios.column_dimensions["A"].width = 24
            for indice in range(2, len(colunas) + 2):
                letra = ws_cenarios.cell(row=1, column=indice).column_letter
                ws_cenarios.column_dimensions[letra].width = 20
            ws_cenarios.freeze_panes = "B2"
        else:
            ws_cenarios.append(["Sem cenários informados."])

        indicadores_norm = _indicadores_normalizados(indicadores)
        if indicadores_norm:
            ws_ind = wb.create_sheet("Indicadores")
            colunas = []
            for indicador in indicadores_norm:
                for chave in indicador:
                    if chave not in colunas and chave not in ("formato", "tipo"):
                        colunas.append(chave)
            ws_ind.append([str(c).capitalize() for c in colunas])
            for celula in ws_ind[1]:
                celula.font = negrito
            for indicador in indicadores_norm:
                linha = []
                for chave in colunas:
                    valor = indicador.get(chave)
                    if valor is None or (_eh_numero(valor) and not math.isfinite(valor)):
                        linha.append("—")
                    elif _eh_numero(valor):
                        linha.append(valor)
                    elif isinstance(valor, bool):
                        linha.append("sim" if valor else "não")
                    else:
                        linha.append(texto_seguro_excel(str(valor)))
                ws_ind.append(linha)
            ws_ind.freeze_panes = "A2"

        ws_premissas = wb.create_sheet("Premissas")
        ws_premissas.append(["Premissas"])
        ws_premissas["A1"].font = negrito
        premissas_finais = _premissas_finais(placar, premissas)
        if premissas_finais:
            for premissa in premissas_finais:
                ws_premissas.append([texto_seguro_excel(premissa)])
        else:
            ws_premissas.append(["Sem premissas informadas."])
        ws_premissas.append([])
        ws_premissas.append([_AVISO])
        ws_premissas.column_dimensions["A"].width = 110

        wb.save(caminho)
        return {"caminho": str(caminho), "arquivo": caminho.name}
    finally:
        wb.close()  # SEC-006: fecha mesmo se save/validação falhar
