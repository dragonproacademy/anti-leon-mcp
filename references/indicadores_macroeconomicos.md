# Indicadores Macroeconômicos — BCB/SGS sem Erro de Periodicidade

> Taxa certa com periodicidade errada é número errado com aparência de certo. Este guia fixa as séries usadas pelo ANTI LEON, o que cada valor significa e como converter sem inventar.

## Séries SGS utilizadas (`consultar_indicadores_bcb`)

| Indicador | Série SGS | Unidade publicada | Periodicidade | O que é |
|---|---|---|---|---|
| Selic meta | **432** | % ao ano | Definida pelo Copom (vale até a próxima reunião) | Meta da taxa Selic; referência de custo de oportunidade e de juros de referência |
| CDI | **12** | % **ao dia** | Diária (dias úteis) | Taxa média diária dos depósitos interfinanceiros; base de remuneração de CDB/fundos (% do CDI) |
| IPCA | **433** | % **no mês** | Mensal | Variação mensal do IPCA; acumulado se calcula, não se lê direto |
| Dólar PTAX venda | **1** | R$/US$ | Diária (dias úteis) | Taxa de câmbio de referência (venda) do BCB |

Fonte: API aberta do Banco Central (`api.bcb.gov.br`, SGS). Toda citação de indicador leva série, valor e **data de referência** (ver `references/citacao_e_evidencias.md`). Se a rede bloquear a consulta, reporte a falha — nunca complete com valor de memória.

## Conversões corretas

### CDI: diário → anual (base 252 dias úteis)

A série 12 publica a taxa **diária**. Anualizar é capitalizar em 252 dias úteis:

```text
CDI_anual = (1 + CDI_diario)^252 − 1        [CDI_diario em fração: ex. 0,00055]
CDI_diario_equivalente = (1 + CDI_anual)^(1/252) − 1
```

- Nunca multiplique o CDI diário por 252 nem por 365 (juro simples disfarçado).
- Rendimento de aplicação a "% do CDI" por N dias úteis: `(1 + CDI_diario × percentual)^N − 1` como aproximação usual de mercado quando o percentual incide sobre a taxa diária — declare a convenção usada; contrato/prospecto do produto prevalece.
- Para comparar com Selic meta (% a.a.), compare sempre na mesma base anual capitalizada.

### IPCA: mensal → acumulado (produto, não soma)

A série 433 publica a variação **de cada mês**. Acumulado de N meses é produto dos fatores:

```text
IPCA_acum_N = Π (1 + IPCA_mes_i) − 1        [i = 1..N, taxas em fração]
```

- Somar os meses subestima o acumulado (ignora o juro sobre juro da inflação).
- "IPCA 12 meses" = produto dos últimos 12 valores mensais da série 433. Declare o mês final da janela ("12 meses até AAAA-MM").
- Correção monetária de valor entre duas datas: `valor × Π(1 + IPCA_mes)` sobre os meses do período, declarando se inclui/exclui os meses extremos conforme o índice contratual.

### Selic meta × Selic efetiva × CDI

- **Selic meta (432)** é a meta anunciada; a Selic efetiva (over) orbita perto dela, e o CDI diário anualizado também. São próximos, não idênticos.
- Para custo de oportunidade em análise econômica, declare qual usou (meta, CDI anualizado) e a data. Misturar "Selic" de uma data com "CDI" de outra sem declarar é premissa escondida.
- Taxa real aproximada: `(1 + taxa_nominal) / (1 + IPCA_acum) − 1` no mesmo período — nunca subtração simples quando a precisão importa.

### PTAX

- Série 1 é a PTAX de **venda** do dia; em fim de semana/feriado vale a última cotação de dia útil — cite a data efetiva, não a data da consulta.
- PTAX é referência oficial, não cotação de balcão: compra/venda real tem spread. Em cálculo de custo de importação/remessa, declare se usou PTAX pura ou PTAX + spread estimado.

## Fração × percentual (convenção das tools)

- **Tools novas** recebem e devolvem taxas em **fração**: `0.105` = 10,5%; `0.28` = 28%.
- **Tools legadas** (`simular_reforma_tributaria`, `gerar_planilha_simulador_excel`) usam parâmetros com sufixo **`_pct`** em **pontos percentuais**: `10.5` = 10,5%; `28.0` = 28%.
- Antes de encadear uma tool na outra, converta explicitamente (`fracao = pct / 100`). Erro de fator 100 é o bug clássico — confira a ordem de grandeza do resultado antes de apresentar.

## Checklist antes de usar indicador em cálculo

- [ ] Série, valor, data de referência e periodicidade registrados no bloco de fontes
- [ ] CDI convertido em base 252 (não multiplicado)
- [ ] IPCA acumulado por produto dos fatores (não somado), janela declarada
- [ ] Taxas comparadas na mesma base (anual × anual, real × real)
- [ ] Fração × `_pct` conferido na fronteira entre tools
- [ ] Se a consulta falhou: falha reportada, nenhum valor inventado
