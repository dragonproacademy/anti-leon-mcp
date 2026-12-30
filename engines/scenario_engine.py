"""Cenários base/otimista/pessimista por multiplicadores sobre o cenário base.

Taxas em fração (0.28 = 28%); multiplicadores são fatores (1.20 = +20%).
"""

from __future__ import annotations

from . import economic_engine, financial_math

__all__ = ["MULTIPLICADORES_PADRAO", "gerar_cenarios", "ranking_cenarios"]

_CAMPOS_MULTIPLICAVEIS = (
    "investimento_inicial",
    "economia_mensal",
    "custos_recorrentes_mensais",
)

MULTIPLICADORES_PADRAO: dict[str, dict[str, float]] = {
    "otimista": {
        "investimento_inicial": 0.90,
        "economia_mensal": 1.20,
        "custos_recorrentes_mensais": 0.90,
    },
    "pessimista": {
        "investimento_inicial": 1.10,
        "economia_mensal": 0.80,
        "custos_recorrentes_mensais": 1.15,
    },
}


def gerar_cenarios(
    cenario_base: dict,
    multiplicadores: dict[str, dict[str, float]] | None = None,
) -> dict[str, dict]:
    """Gera base + cenários multiplicados, cada um via ``analisar_cenario``.

    ``cenario_base`` aceita as chaves de ``economic_engine.analisar_cenario``
    (``investimento_inicial`` e ``economia_mensal`` obrigatórias).
    ``multiplicadores`` mapeia nome do cenário -> {campo: fator}; só os
    campos investimento/economia/custos recorrentes são multiplicáveis —
    horizonte e taxa de desconto são premissas, não variáveis de cenário.
    """
    for obrigatoria in ("investimento_inicial", "economia_mensal"):
        if obrigatoria not in cenario_base:
            raise ValueError(f"cenario_base sem '{obrigatoria}'")

    if multiplicadores is None:
        multiplicadores = MULTIPLICADORES_PADRAO

    cenarios: dict[str, dict] = {"base": economic_engine.analisar_cenario(**cenario_base)}
    for nome, fatores in multiplicadores.items():
        if nome == "base":
            raise ValueError("'base' é reservado ao cenário sem multiplicadores")
        desconhecidos = set(fatores) - set(_CAMPOS_MULTIPLICAVEIS)
        if desconhecidos:
            raise ValueError(
                f"campos não multiplicáveis em '{nome}': {sorted(desconhecidos)}"
            )
        parametros = dict(cenario_base)
        for campo, fator in fatores.items():
            financial_math.validar_numero_finito(fator, f"multiplicador {nome}.{campo}")
            if fator < 0:
                raise ValueError(f"multiplicador negativo em '{nome}.{campo}'")
            parametros[campo] = parametros.get(campo, 0.0) * fator
        cenarios[nome] = economic_engine.analisar_cenario(**parametros)
    return cenarios


def ranking_cenarios(cenarios: dict[str, dict]) -> list[dict]:
    """Ordena os cenários de ``gerar_cenarios`` por VPL (maior primeiro)."""
    ranking = [
        {
            "cenario": nome,
            "vpl": resultado["placar_do_caixa"]["vpl"],
            "payback_meses": resultado["placar_do_caixa"]["payback_meses"],
            "acumulado_horizonte": resultado["placar_do_caixa"]["acumulado_horizonte"],
        }
        for nome, resultado in cenarios.items()
    ]
    return sorted(ranking, key=lambda item: item["vpl"], reverse=True)
