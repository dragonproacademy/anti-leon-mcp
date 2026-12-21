"""Operação: custo real da folha, precificação por margem e PF vs. PJ.

Taxas/alíquotas em fração decimal (0.28 = 28%); ver
``engines.financial_math``. Nenhum encargo, imposto ou alíquota é
presumido: tudo é informado pelo chamador. Simulação aritmética
simplificada, não parecer trabalhista/tributário.
"""

from __future__ import annotations

import math

__all__ = ["comparar_pf_pj", "custo_folha_real", "precificacao_margem"]


def _validar_numero(valor: float, nome: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{nome} deve ser número; recebido {valor!r}")
    if not math.isfinite(valor):
        raise ValueError(f"{nome} deve ser finito; recebido {valor!r}")


def _validar_fracao(valor: float, nome: str) -> None:
    if not 0 <= valor <= 1:
        raise ValueError(f"{nome} deve ser fração em [0, 1]; ex.: 0.28 = 28%")


def custo_folha_real(
    salario_mensal: float,
    encargos_fracao: float,
    beneficios_mensais: float,
    provisoes_fracao: float,
) -> dict:
    """Custo mensal real de um colaborador a partir das frações informadas.

    ``encargos_fracao`` e ``provisoes_fracao`` incidem sobre o salário:
    custo = ``salario * (1 + encargos + provisoes) + beneficios``.
    Nenhum encargo ou provisão é presumido — o que não estiver nas
    frações/benefícios informados não entra no custo.
    """
    for nome, valor in [
        ("salario_mensal", salario_mensal),
        ("encargos_fracao", encargos_fracao),
        ("beneficios_mensais", beneficios_mensais),
        ("provisoes_fracao", provisoes_fracao),
    ]:
        _validar_numero(valor, nome)
    if salario_mensal < 0 or beneficios_mensais < 0:
        raise ValueError("salario_mensal e beneficios_mensais devem ser >= 0")
    if encargos_fracao < 0 or provisoes_fracao < 0:
        raise ValueError(
            "encargos_fracao e provisoes_fracao devem ser >= 0 "
            "(fração sobre o salário: 0.28 = 28%)"
        )

    encargos_valor = salario_mensal * encargos_fracao
    provisoes_valor = salario_mensal * provisoes_fracao
    custo_mensal = salario_mensal + encargos_valor + provisoes_valor + beneficios_mensais
    return {
        "salario_mensal": salario_mensal,
        "encargos_valor_mensal": encargos_valor,
        "provisoes_valor_mensal": provisoes_valor,
        "beneficios_mensais": beneficios_mensais,
        "custo_mensal_real": custo_mensal,
        "custo_anual_real": custo_mensal * 12,
        "multiplicador_sobre_salario": (
            custo_mensal / salario_mensal if salario_mensal > 0 else None
        ),
        "premissas": [
            "Encargos e provisões são frações sobre o salário "
            "informadas pelo chamador (0.28 = 28%); nenhum encargo, "
            "benefício ou provisão é presumido pela engine.",
            "Benefícios entram pelo valor mensal informado, sem "
            "incidência de encargos sobre eles neste modelo.",
            "Custo anual = mensal x 12, sem reajuste salarial ou de "
            "benefícios no período.",
        ],
    }


def precificacao_margem(
    custo_unitario: float,
    margem_desejada_fracao: float,
    impostos_fracao: float,
    taxas_fracao: float,
) -> dict:
    """Preço pela margem sobre o preço de venda (markup divisor).

    ``preco = custo / (1 - margem - impostos - taxas)``, com margem,
    impostos e taxas como frações DO PREÇO (não do custo). Se a soma
    das frações for >= 1, não existe preço finito que entregue a
    margem — erro explícito, nunca preço infinito ou negativo.
    """
    for nome, valor in [
        ("custo_unitario", custo_unitario),
        ("margem_desejada_fracao", margem_desejada_fracao),
        ("impostos_fracao", impostos_fracao),
        ("taxas_fracao", taxas_fracao),
    ]:
        _validar_numero(valor, nome)
    if custo_unitario < 0:
        raise ValueError("custo_unitario deve ser >= 0")
    _validar_fracao(margem_desejada_fracao, "margem_desejada_fracao")
    _validar_fracao(impostos_fracao, "impostos_fracao")
    _validar_fracao(taxas_fracao, "taxas_fracao")
    soma = margem_desejada_fracao + impostos_fracao + taxas_fracao
    if soma >= 1:
        raise ValueError(
            "margem + impostos + taxas deve ser < 1 (frações do preço: "
            f"0.20 = 20%); soma recebida {soma:.4f} — não há preço "
            "finito que entregue essa margem"
        )

    divisor = 1.0 - soma
    preco = custo_unitario / divisor
    return {
        "custo_unitario": custo_unitario,
        "preco_venda": preco,
        "markup_divisor": divisor,
        "markup_sobre_custo": preco / custo_unitario if custo_unitario > 0 else None,
        "margem_valor": preco * margem_desejada_fracao,
        "impostos_valor": preco * impostos_fracao,
        "taxas_valor": preco * taxas_fracao,
        "premissas": [
            "Margem, impostos e taxas são frações DO PREÇO de venda "
            "(0.20 = 20% do preço), não do custo — margem sobre preço "
            "e markup sobre custo são coisas diferentes.",
            "Impostos e taxas só entram pelas frações informadas; "
            "nenhuma alíquota é presumida. Custos fixos rateados só "
            "entram se já estiverem dentro do custo_unitario.",
            "Preço calculado é o necessário para a margem desejada "
            "nestas premissas; não garante que o mercado aceite o preço.",
        ],
    }


def comparar_pf_pj(
    receita_mensal: float,
    aliquota_pf: float,
    aliquota_pj: float,
    custo_pj_mensal: float,
    pro_labore_mensal: float = 0.0,
    aliquota_pro_labore: float = 0.0,
) -> dict:
    """Compara receber a mesma receita mensal via PF vs. via PJ.

    PF: imposto = ``receita * aliquota_pf``.
    PJ: custo = ``receita * aliquota_pj + custo_pj_mensal +
    pro_labore * aliquota_pro_labore``. O pró-labore em si NÃO é
    subtraído como custo (é remuneração do sócio, não perda); só o
    tributo informado sobre ele entra. Dividendos, INSS e qualquer
    outro tributo não são presumidos além do que as alíquotas e o
    custo informados já contiverem.
    """
    for nome, valor in [
        ("receita_mensal", receita_mensal),
        ("aliquota_pf", aliquota_pf),
        ("aliquota_pj", aliquota_pj),
        ("custo_pj_mensal", custo_pj_mensal),
        ("pro_labore_mensal", pro_labore_mensal),
        ("aliquota_pro_labore", aliquota_pro_labore),
    ]:
        _validar_numero(valor, nome)
    if receita_mensal < 0 or custo_pj_mensal < 0 or pro_labore_mensal < 0:
        raise ValueError("receita_mensal, custo_pj_mensal e pro_labore_mensal devem ser >= 0")
    _validar_fracao(aliquota_pf, "aliquota_pf")
    _validar_fracao(aliquota_pj, "aliquota_pj")
    _validar_fracao(aliquota_pro_labore, "aliquota_pro_labore")

    imposto_pf = receita_mensal * aliquota_pf
    liquido_pf = receita_mensal - imposto_pf

    imposto_pj = receita_mensal * aliquota_pj
    imposto_pro_labore = pro_labore_mensal * aliquota_pro_labore
    custo_total_pj = imposto_pj + custo_pj_mensal + imposto_pro_labore
    liquido_pj = receita_mensal - custo_total_pj

    diferenca = liquido_pj - liquido_pf
    melhor = "pj" if diferenca > 0 else "pf" if diferenca < 0 else "empate"
    alertas = []
    if pro_labore_mensal > receita_mensal:
        alertas.append(
            "pro_labore_mensal maior que a receita_mensal: confira as "
            "premissas (o modelo não impede, mas é incomum)."
        )
    return {
        "receita_mensal": receita_mensal,
        "imposto_pf_mensal": imposto_pf,
        "liquido_pf_mensal": liquido_pf,
        "carga_efetiva_pf": aliquota_pf if receita_mensal > 0 else None,
        "imposto_pj_mensal": imposto_pj,
        "imposto_pro_labore_mensal": imposto_pro_labore,
        "custo_pj_mensal": custo_pj_mensal,
        "custo_total_pj_mensal": custo_total_pj,
        "liquido_pj_mensal": liquido_pj,
        "carga_efetiva_pj": (
            custo_total_pj / receita_mensal if receita_mensal > 0 else None
        ),
        "diferenca_liquido_pj_menos_pf_mensal": diferenca,
        "diferenca_liquido_pj_menos_pf_anual": diferenca * 12,
        "melhor_opcao_nas_premissas": melhor,
        "alertas": alertas,
        "premissas": [
            "Alíquotas informadas pelo chamador (fração: 0.28 = 28%); "
            "nenhuma alíquota de PF, PJ ou pró-labore é presumida.",
            "Dividendos e INSS NÃO são presumidos além do informado: "
            "se incidirem, devem estar dentro de aliquota_pj, "
            "aliquota_pro_labore ou custo_pj_mensal.",
            "O pró-labore em si não é custo (é remuneração do sócio); "
            "só o tributo informado sobre ele entra no custo da PJ.",
            "Custo PJ mensal (contabilidade etc.) só entra pelo valor "
            "informado; receita constante, sem deduções, créditos ou "
            "mudança de faixa/regime no período.",
            "Comparação aritmética simplificada nas premissas "
            "informadas; validar regime e estrutura com contador.",
        ],
    }
