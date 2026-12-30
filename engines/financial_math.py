"""Matemática financeira básica — núcleo único das engines.

CONVENÇÃO DE TAXAS (vale para todo o pacote ``engines``):
    Taxas são frações decimais: ``0.28`` significa 28%, ``0.01`` significa 1%.
    Valores em pontos percentuais (``28.0`` = 28%) só aparecem com sufixo
    ``_pct`` no nome ou nas funções de conversão ``pct_para_fracao`` /
    ``fracao_para_pct``. Nunca passe ``28`` onde uma fração é esperada.

PRECISÃO (PERF-005 — limitação conhecida e aceita):
    As engines calculam em ``float`` (IEEE 754), **não** em
    ``Decimal``. Isso é deliberado: são simulações/estimativas de
    planejamento (VPL, TIR, payback, múltiplos), não escrituração
    contábil nem apuração fiscal — o erro de representação (~1e-12
    relativo) é ordens de magnitude menor que a incerteza das
    premissas. Migrar tudo para ``Decimal`` custaria desempenho e
    compatibilidade (``**`` fracionário, ``math.log``) sem ganho
    decisório. Regras que decorrem disso:

    - Nenhuma engine arredonda valores intermediários nem o retorno:
      o resultado sai em precisão cheia e o arredondamento final é
      só de apresentação (ex.: 2 casas para moeda), feito uma única
      vez pelo chamador — nunca encadeie cálculo sobre valor já
      arredondado para exibição.
    - Não compare resultados monetários com ``==``; use tolerância
      (ex.: ``abs(a - b) < 0.01``).
    - Valor que virar documento fiscal/contábil (guia, nota, livro)
      deve ser recalculado fora daqui, no sistema de escrituração,
      com a regra de arredondamento da norma aplicável.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

__all__ = [
    "MAX_HORIZONTE_ANOS",
    "MAX_HORIZONTE_MESES",
    "acumular_ipca",
    "acumular_taxas",
    "anualizar_cdi_diaria",
    "cdi_diario_de_anual",
    "corrigir_por_ipca",
    "fracao_para_pct",
    "payback_descontado",
    "payback_simples",
    "pct_para_fracao",
    "roi",
    "taxa_anual_de_mensal",
    "taxa_mensal_de_anual",
    "tir",
    "valor_futuro",
    "validar_horizonte_anos",
    "validar_horizonte_meses",
    "validar_numero_finito",
    "valor_presente",
    "vpl",
]

# Tetos de horizonte (auditoria ponytail-audit, achado 2): engine que
# monta lista por mês/ano com prazo sem teto mata o processo por memória
# num erro de unidade do chamador. 100 anos cobre qualquer planejamento.
MAX_HORIZONTE_MESES = 1200
MAX_HORIZONTE_ANOS = 100


def validar_numero_finito(valor: float, nome: str) -> None:
    """Recusa NaN/infinito/não-número (achado 3): comparação com NaN é
    sempre falsa, então checagem ``valor < 0`` sozinha deixa NaN passar."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{nome} deve ser número; recebido {valor!r}")
    if not math.isfinite(valor):
        raise ValueError(f"{nome} deve ser finito; recebido {valor!r}")


def validar_horizonte_meses(valor: int, nome: str = "horizonte_meses") -> None:
    """Prazo em meses: inteiro em [1, MAX_HORIZONTE_MESES]."""
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(f"{nome} deve ser inteiro positivo; recebido {valor!r}")
    if not 1 <= valor <= MAX_HORIZONTE_MESES:
        raise ValueError(
            f"{nome} deve estar entre 1 e {MAX_HORIZONTE_MESES} meses; "
            f"recebido {valor!r}"
        )


def validar_horizonte_anos(
    valor: float, nome: str = "anos", minimo: float = 0
) -> None:
    """Prazo em anos: número finito em [minimo, MAX_HORIZONTE_ANOS]."""
    validar_numero_finito(valor, nome)
    if not minimo <= valor <= MAX_HORIZONTE_ANOS:
        raise ValueError(
            f"{nome} deve estar entre {minimo:g} e {MAX_HORIZONTE_ANOS} "
            f"anos; recebido {valor!r}"
        )


def _validar_taxa(taxa: float, nome: str = "taxa") -> None:
    validar_numero_finito(taxa, nome)
    if taxa <= -1:
        raise ValueError(f"{nome} deve ser maior que -1 (fração); recebido {taxa!r}")


def pct_para_fracao(pct: float) -> float:
    """Converte pontos percentuais para fração decimal: 28.0 -> 0.28."""
    return pct / 100.0


def fracao_para_pct(fracao: float) -> float:
    """Converte fração decimal para pontos percentuais: 0.28 -> 28.0."""
    return fracao * 100.0


def acumular_taxas(taxas: Iterable[float]) -> float:
    """Acumula taxas por produto: ``prod(1 + t) - 1`` (nunca pela soma).

    Ex.: [0.01, 0.02] -> 0.0302, e não 0.03.
    """
    acumulado = 1.0
    for taxa in taxas:
        _validar_taxa(taxa, "variação")
        acumulado *= 1.0 + taxa
    return acumulado - 1.0


def acumular_ipca(variacoes_mensais: Iterable[float]) -> float:
    """IPCA acumulado no período, a partir das variações mensais em fração.

    A acumulação é multiplicativa: ``prod(1 + v_i) - 1``. Somar as variações
    mensais subestima a inflação acumulada.
    """
    return acumular_taxas(variacoes_mensais)


def corrigir_por_ipca(valor: float, variacoes_mensais: Iterable[float]) -> float:
    """Corrige ``valor`` pelo IPCA acumulado das variações mensais (fração)."""
    return valor * (1.0 + acumular_ipca(variacoes_mensais))


def taxa_mensal_de_anual(taxa_anual: float) -> float:
    """Taxa mensal equivalente (juros compostos): ``(1 + t) ** (1/12) - 1``."""
    _validar_taxa(taxa_anual, "taxa_anual")
    return (1.0 + taxa_anual) ** (1.0 / 12.0) - 1.0


def taxa_anual_de_mensal(taxa_mensal: float) -> float:
    """Taxa anual equivalente (juros compostos): ``(1 + t) ** 12 - 1``."""
    _validar_taxa(taxa_mensal, "taxa_mensal")
    return (1.0 + taxa_mensal) ** 12 - 1.0


def anualizar_cdi_diaria(taxa_diaria: float, dias_uteis_ano: int = 252) -> float:
    """Anualiza uma taxa diária de CDI na base de 252 dias úteis.

    O CDI é divulgado como taxa anual em base 252 dias úteis; a taxa de um
    dia útil é ``(1 + CDI_anual) ** (1/252) - 1``. Esta função faz o caminho
    inverso: ``(1 + taxa_diaria) ** 252 - 1``. ``taxa_diaria`` é fração
    (ex.: 0.0005 = 0,05% ao dia útil) e o retorno também é fração anual.
    Não use 365/360 dias: a convenção do CDI é 252 dias úteis.
    """
    _validar_taxa(taxa_diaria, "taxa_diaria")
    if dias_uteis_ano <= 0:
        raise ValueError("dias_uteis_ano deve ser positivo (convenção CDI: 252)")
    return (1.0 + taxa_diaria) ** dias_uteis_ano - 1.0


def cdi_diario_de_anual(taxa_anual: float, dias_uteis_ano: int = 252) -> float:
    """Taxa de CDI por dia útil a partir da taxa anual (base 252, frações)."""
    _validar_taxa(taxa_anual, "taxa_anual")
    if dias_uteis_ano <= 0:
        raise ValueError("dias_uteis_ano deve ser positivo (convenção CDI: 252)")
    return (1.0 + taxa_anual) ** (1.0 / dias_uteis_ano) - 1.0


def valor_futuro(valor_presente_: float, taxa: float, periodos: float) -> float:
    """``VP * (1 + taxa) ** periodos`` (taxa em fração por período)."""
    _validar_taxa(taxa)
    return valor_presente_ * (1.0 + taxa) ** periodos


def valor_presente(valor_futuro_: float, taxa: float, periodos: float) -> float:
    """``VF / (1 + taxa) ** periodos`` (taxa em fração por período)."""
    _validar_taxa(taxa)
    return valor_futuro_ / (1.0 + taxa) ** periodos


def vpl(taxa_desconto: float, fluxos: Sequence[float]) -> float:
    """Valor presente líquido: ``sum(f_t / (1 + taxa) ** t)``.

    ``fluxos[0]`` ocorre hoje (t=0, sem desconto) — normalmente o
    investimento inicial negativo. ``taxa_desconto`` é fração por período
    dos fluxos (fluxos mensais pedem taxa mensal).
    """
    _validar_taxa(taxa_desconto, "taxa_desconto")
    for fluxo in fluxos:
        validar_numero_finito(fluxo, "fluxo")
    return sum(fluxo / (1.0 + taxa_desconto) ** t for t, fluxo in enumerate(fluxos))


def tir(
    fluxos: Sequence[float],
    chute_inicial: float = 0.1,
    tolerancia: float = 1e-10,
    max_iteracoes: int = 200,
) -> float | None:
    """Taxa interna de retorno por período (fração), ou ``None`` sem raiz.

    Implementação simples (Newton com fallback de bisseção). Retorna
    ``None`` quando os fluxos não trocam de sinal ou a raiz não é
    encontrada — nesses casos a TIR não está definida, não é zero.
    """
    if not fluxos or all(f >= 0 for f in fluxos) or all(f <= 0 for f in fluxos):
        return None

    def derivada(taxa: float) -> float:
        return sum(
            -t * fluxo / (1.0 + taxa) ** (t + 1) for t, fluxo in enumerate(fluxos)
        )

    taxa = chute_inicial
    for _ in range(max_iteracoes):
        valor = vpl(taxa, fluxos)
        if abs(valor) < tolerancia:
            return taxa
        d = derivada(taxa)
        if d == 0 or not math.isfinite(d):
            break
        nova = taxa - valor / d
        if nova <= -1 or not math.isfinite(nova):
            break
        if abs(nova - taxa) < tolerancia:
            return nova
        taxa = nova

    # Fallback: bisseção em [-0.9, 10] se houver troca de sinal no intervalo.
    lo, hi = -0.9, 10.0
    f_lo, f_hi = vpl(lo, fluxos), vpl(hi, fluxos)
    if f_lo == 0:
        return lo
    if f_lo * f_hi > 0:
        return None
    for _ in range(max_iteracoes):
        meio = (lo + hi) / 2.0
        f_meio = vpl(meio, fluxos)
        if abs(f_meio) < tolerancia:
            return meio
        if f_lo * f_meio < 0:
            hi, f_hi = meio, f_meio
        else:
            lo, f_lo = meio, f_meio
    return (lo + hi) / 2.0


def _payback(
    investimento: float,
    fluxos: float | Iterable[float],
    taxa_por_periodo: float,
) -> float | None:
    validar_numero_finito(investimento, "investimento")
    if investimento < 0:
        raise ValueError("investimento deve ser >= 0")
    if investimento == 0:
        return 0.0
    _validar_taxa(taxa_por_periodo, "taxa_por_periodo")

    if isinstance(fluxos, (int, float)):
        fluxo_constante = float(fluxos)
        if fluxo_constante <= 0:
            return None
        if taxa_por_periodo == 0:
            return investimento / fluxo_constante
        # Fluxo constante descontado: itera até recuperar ou desistir.
        sequencia: Iterable[float] = [fluxo_constante] * 12000
    else:
        sequencia = fluxos

    acumulado = 0.0
    for periodo, fluxo in enumerate(sequencia, start=1):
        validar_numero_finito(fluxo, "fluxo")
        fluxo_descontado = fluxo / (1.0 + taxa_por_periodo) ** periodo
        # Achado 5: mês de prejuízo entra no acumulado. Interpolar só
        # dentro do mês positivo que cruza o investimento.
        if fluxo_descontado > 0 and acumulado + fluxo_descontado >= investimento:
            restante = investimento - acumulado
            return (periodo - 1) + restante / fluxo_descontado
        acumulado += fluxo_descontado
    return None


def payback_simples(
    investimento: float, fluxos: float | Iterable[float]
) -> float | None:
    """Períodos até recuperar ``investimento`` (interpolado no período).

    ``fluxos`` pode ser um fluxo constante por período ou uma sequência de
    fluxos por período (o primeiro ocorre no período 1). Retorna ``None``
    se o investimento nunca é recuperado nos fluxos dados.
    """
    return _payback(investimento, fluxos, 0.0)


def payback_descontado(
    investimento: float,
    fluxos: float | Iterable[float],
    taxa_por_periodo: float,
) -> float | None:
    """Como ``payback_simples``, descontando cada fluxo à taxa dada (fração)."""
    return _payback(investimento, fluxos, taxa_por_periodo)


def roi(ganho_liquido: float, investimento: float) -> float:
    """Retorno sobre o investimento como fração: ``ganho_liquido / investimento``.

    ``ganho_liquido`` é o ganho já líquido do investimento (fluxos recebidos
    menos o investimento). Ex.: investiu 1000, recebeu 1300 no total ->
    ganho_liquido=300 -> roi=0.30 (30%; use ``fracao_para_pct`` p/ exibir).
    """
    validar_numero_finito(ganho_liquido, "ganho_liquido")
    validar_numero_finito(investimento, "investimento")
    if investimento <= 0:
        raise ValueError("investimento deve ser positivo para calcular ROI")
    return ganho_liquido / investimento
