"""Regressão dos 6 Must fix da auditoria ponytail-audit (achado 14).

Um teste por achado, só o caso concreto do relatório
(~/workspace/your_files/ponytail-audit-anti-leon.md).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import server  # noqa: E402
from engines import (  # noqa: E402
    annual_savings,
    cash_flow,
    consortium_engine,
    economic_engine,
    financial_math,
    holding_engine,
    money_leak_radar,
    tax_comparator,
    valuation_engine,
    wealth_engine,
    working_capital,
)

NAN = float("nan")
INF = float("inf")


def test_1_gitignore_biblioteca_privada():
    linhas = (PROJECT_ROOT / ".gitignore").read_text().splitlines()
    assert "knowledge_base/*" in linhas
    for liberado in (
        "!knowledge_base/.gitkeep",
        "!knowledge_base/INDEX.md",
        "!knowledge_base/essencial-*.md",
        "!knowledge_base/lei-*.md",
    ):
        assert liberado in linhas
    # Livro integral (nome fora dos padrões públicos) fica ignorado:
    # nenhuma liberação genérica pode existir.
    assert "!knowledge_base/*" not in linhas
    assert "!knowledge_base/*.md" not in linhas


def test_2_horizonte_com_teto():
    with pytest.raises(ValueError):
        economic_engine.analisar_cenario(1000, 100, horizonte_meses=10**9)
    with pytest.raises(ValueError):
        wealth_engine.projetar_patrimonio(0, 100, 0.10, anos=10_000)
    with pytest.raises(ValueError):
        consortium_engine.analisar_consorcio(100_000, 0.20, 0.02, prazo_meses=10**9)
    with pytest.raises(ValueError):
        holding_engine.comparar_holding_locacao(1000, 0.27, 0.11, anos=10_000)
    with pytest.raises(ValueError):
        cash_flow.projetar_fluxo_caixa(0, 100, 50, meses=10**9)
    with pytest.raises(ValueError):
        valuation_engine.valuation_empresa(
            1000, 100, 1, 5, 50, 0.05, 0.12, anos_projecao=10_000
        )
    # Dentro do teto continua funcionando.
    assert economic_engine.placar_do_caixa(1200, 100, horizonte_meses=1200)


def test_3_nan_infinito_recusados():
    with pytest.raises(ValueError):
        annual_savings.resumo_economia(NAN, 100)
    with pytest.raises(ValueError):
        annual_savings.custo_da_inercia(100, anos=INF)
    with pytest.raises(ValueError):
        working_capital.analisar_capital_de_giro(1000, prazo_recebimento_dias=NAN)
    with pytest.raises(ValueError):
        money_leak_radar.radar_vazamentos([{"nome": "x", "custo_mensal": NAN}])
    with pytest.raises(ValueError):
        economic_engine.analisar_cenario(1000, NAN)
    # Tool devolve erro estruturado, não exceção crua (MCP-006).
    saida = server.custo_da_inercia(100, anos=INF)
    assert saida["sucesso"] is False


def test_4_credito_custo_negativos_recusados():
    base = {"nome": "regime", "aliquota": 0.10}
    with pytest.raises(ValueError):
        tax_comparator.comparar_regimes(
            100_000, [{**base, "creditos_fixos_anuais": -5000}]
        )
    with pytest.raises(ValueError):
        tax_comparator.comparar_regimes(
            100_000, [{**base, "custos_fixos_anuais": -1}]
        )
    with pytest.raises(ValueError):
        tax_comparator.comparar_regimes(
            100_000, [{**base, "creditos_fixos_anuais": NAN}]
        )


def test_5_payback_conta_mes_de_prejuizo():
    # -50 + 150 = 100: recupera no fim do mês 2, não em 1,67.
    assert financial_math.payback_simples(100, [-50, 150]) == pytest.approx(2.0)
    assert financial_math.payback_simples(100, [50, 50]) == pytest.approx(2.0)
    assert financial_math.payback_simples(100, [-50, 100]) is None


def test_6_symlink_fora_de_output_recusado(monkeypatch, tmp_path):
    output = tmp_path / "output"
    output.mkdir()
    monkeypatch.setattr(server, "OUTPUT_DIR", output)
    fora = tmp_path / "fora.docx"
    fora.write_text("original")
    try:
        (output / "parecer.docx").symlink_to(fora)
        (output / "simulador_anti_leon_empresa.xlsx").symlink_to(
            tmp_path / "fora.xlsx"
        )
    except OSError:
        pytest.skip("symlink não suportado neste ambiente")
    (tmp_path / "fora.xlsx").write_text("original")

    saida_word = server.gerar_documento_word("Parecer", "Texto.", "parecer")
    assert isinstance(saida_word, dict)  # erro estruturado, não sucesso
    assert fora.read_text() == "original"

    # Excel propaga ValueError de validação (MCP-001).
    with pytest.raises(ValueError):
        server.gerar_planilha_simulador_excel("empresa", 100000, 40000, 25000)
    assert (tmp_path / "fora.xlsx").read_text() == "original"
