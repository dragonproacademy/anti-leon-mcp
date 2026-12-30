"""Comparador de cargas/regimes tributários com premissas explícitas.

Taxas e alíquotas em fração decimal (0.28 = 28%); ver
``engines.financial_math``. As alíquotas são SEMPRE informadas pelo
chamador — esta engine não presume alíquota de nenhum regime.

Premissas estruturais (não negociáveis dentro do cálculo):
1. FOLHA SEM CRÉDITO: despesa com folha de pagamento NÃO gera crédito
   (IBS/CBS creditam insumos, não folha). ``folha_anual`` é aceita só
   para deixar a premissa visível no resultado; ela nunca reduz imposto.
2. SEM DUPLA DEDUÇÃO DO SPLIT PAYMENT: o split é forma de recolhimento
   antecipado do mesmo imposto, não um imposto a mais. A parcela
   recolhida via split é reportada, mas nunca somada ao custo total.
"""

from __future__ import annotations

from . import financial_math

__all__ = ["carga_efetiva", "comparar_cargas", "comparar_regimes"]

_CHAVES_REGIME = {
    "nome",
    "aliquota",
    "base_calculo_fracao",
    "creditos_fixos_anuais",
    "custos_fixos_anuais",
    "gera_credito_insumos",
    "aliquota_credito",
    "recolhimento_via_split_fracao",
}


def carga_efetiva(imposto_anual: float, faturamento_anual: float) -> float:
    """Carga efetiva como fração do faturamento (0.12 = 12%)."""
    financial_math.validar_numero_finito(imposto_anual, "imposto_anual")
    financial_math.validar_numero_finito(faturamento_anual, "faturamento_anual")
    if faturamento_anual <= 0:
        raise ValueError("faturamento_anual deve ser positivo")
    return imposto_anual / faturamento_anual


def _validar_fracao(valor: float, nome: str) -> None:
    if not 0 <= valor <= 1:
        raise ValueError(f"{nome} deve ser fração em [0, 1]; ex.: 0.28 = 28%")


def comparar_regimes(
    faturamento_anual: float,
    regimes: list[dict],
    folha_anual: float = 0.0,
    insumos_creditaveis_anuais: float = 0.0,
    aliquota_credito: float = 0.0,
) -> dict:
    """Compara regimes sobre o mesmo faturamento anual.

    Cada regime é um dict:
        nome (str, obrigatório)
        aliquota (fração, obrigatória) — aplicada sobre a base
        base_calculo_fracao (fração do faturamento que é base; padrão 1.0)
        creditos_fixos_anuais (padrão 0)
        custos_fixos_anuais (padrão 0) — ex.: contabilidade do regime
        gera_credito_insumos (bool, padrão False) — se True, credita
            ``insumos_creditaveis_anuais * aliquota_credito``
        aliquota_credito (fração; padrão: a global do parâmetro)
        recolhimento_via_split_fracao (fração do imposto líquido
            recolhida via split payment; apenas informativa)

    Créditos são limitados ao imposto bruto; o excedente é reportado,
    não vira imposto negativo. Retorna resultados ordenados por custo
    total anual (imposto líquido + custos fixos), o melhor regime e as
    premissas aplicadas.
    """
    financial_math.validar_numero_finito(faturamento_anual, "faturamento_anual")
    financial_math.validar_numero_finito(folha_anual, "folha_anual")
    financial_math.validar_numero_finito(
        insumos_creditaveis_anuais, "insumos_creditaveis_anuais"
    )
    financial_math.validar_numero_finito(aliquota_credito, "aliquota_credito")
    if faturamento_anual <= 0:
        raise ValueError("faturamento_anual deve ser positivo")
    if not regimes:
        raise ValueError("informe ao menos um regime")
    if folha_anual < 0 or insumos_creditaveis_anuais < 0:
        raise ValueError("folha_anual e insumos_creditaveis_anuais devem ser >= 0")
    _validar_fracao(aliquota_credito, "aliquota_credito")

    resultados = []
    for regime in regimes:
        desconhecidas = set(regime) - _CHAVES_REGIME
        if desconhecidas:
            raise ValueError(
                f"chaves desconhecidas no regime {regime.get('nome')!r}: "
                f"{sorted(desconhecidas)}"
            )
        if "nome" not in regime or "aliquota" not in regime:
            raise ValueError("cada regime precisa de 'nome' e 'aliquota' (fração)")

        aliquota = regime["aliquota"]
        base_fracao = regime.get("base_calculo_fracao", 1.0)
        aliq_credito = regime.get("aliquota_credito", aliquota_credito)
        split_fracao = regime.get("recolhimento_via_split_fracao", 0.0)
        _validar_fracao(aliquota, f"aliquota de {regime['nome']}")
        _validar_fracao(base_fracao, f"base_calculo_fracao de {regime['nome']}")
        _validar_fracao(aliq_credito, f"aliquota_credito de {regime['nome']}")
        _validar_fracao(split_fracao, f"recolhimento_via_split_fracao de {regime['nome']}")
        # Achado 4: crédito/custo fixo negativo inverte a conta em silêncio.
        creditos_fixos = regime.get("creditos_fixos_anuais", 0.0)
        custos_fixos = regime.get("custos_fixos_anuais", 0.0)
        financial_math.validar_numero_finito(
            creditos_fixos, f"creditos_fixos_anuais de {regime['nome']}"
        )
        financial_math.validar_numero_finito(
            custos_fixos, f"custos_fixos_anuais de {regime['nome']}"
        )
        if creditos_fixos < 0 or custos_fixos < 0:
            raise ValueError(
                f"creditos_fixos_anuais e custos_fixos_anuais de "
                f"{regime['nome']!r} devem ser >= 0"
            )

        base = faturamento_anual * base_fracao
        imposto_bruto = base * aliquota
        credito_insumos = (
            insumos_creditaveis_anuais * aliq_credito
            if regime.get("gera_credito_insumos", False)
            else 0.0
        )
        creditos_totais = credito_insumos + creditos_fixos
        creditos_aplicados = min(creditos_totais, imposto_bruto)
        imposto_liquido = imposto_bruto - creditos_aplicados

        resultados.append(
            {
                "nome": regime["nome"],
                "base_calculo": base,
                "aliquota": aliquota,
                "imposto_bruto_anual": imposto_bruto,
                "credito_insumos_anual": credito_insumos,
                "credito_folha_anual": 0.0,  # premissa 1: folha não credita
                "creditos_aplicados_anual": creditos_aplicados,
                "creditos_excedentes_anual": creditos_totais - creditos_aplicados,
                "imposto_liquido_anual": imposto_liquido,
                "carga_efetiva": carga_efetiva(imposto_liquido, faturamento_anual),
                "custos_fixos_anuais": custos_fixos,
                # Premissa 2: split é recolhimento, não custo adicional.
                "recolhido_via_split_anual": imposto_liquido * split_fracao,
                "custo_total_anual": imposto_liquido + custos_fixos,
            }
        )

    resultados.sort(key=lambda item: item["custo_total_anual"])
    return {
        "faturamento_anual": faturamento_anual,
        "resultados": resultados,
        "melhor_regime": resultados[0]["nome"],
        "diferenca_melhor_pior_anual": (
            resultados[-1]["custo_total_anual"] - resultados[0]["custo_total_anual"]
        ),
        "premissas": [
            "Alíquotas e bases informadas pelo chamador (fração: 0.28 = 28%); "
            "nenhuma alíquota de regime é presumida pela engine.",
            "Folha de pagamento NÃO gera crédito: credito_folha_anual é "
            "sempre 0, qualquer que seja folha_anual.",
            "Split payment é recolhimento antecipado do mesmo imposto: a "
            "parcela via split é informativa e NÃO é somada ao custo total "
            "(sem dupla dedução).",
            "Créditos limitados ao imposto bruto; excedente não gera "
            "imposto negativo.",
            "Custo total = imposto líquido + custos fixos do regime.",
        ],
    }


def comparar_cargas(
    faturamento_anual: float, cargas: dict[str, float]
) -> dict:
    """Comparação direta de cargas efetivas já conhecidas (frações).

    Atalho para quando só se tem a carga efetiva de cada opção
    (ex.: {"atual": 0.18, "novo": 0.14}); delega a ``comparar_regimes``.
    """
    regimes = [{"nome": nome, "aliquota": carga} for nome, carga in cargas.items()]
    return comparar_regimes(faturamento_anual, regimes)
