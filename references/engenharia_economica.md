# Engenharia Econômica — O Número que Decide

> Estratégia tributária sem engenharia econômica é opinião com artigo citado. Este guia define os cálculos-padrão do ANTI LEON: toda recomendação relevante responde quanto economiza por ano, em quanto tempo se paga, qual o retorno, qual o valor presente e quanto custa não fazer nada.

## Convenções (valem para todas as tools econômicas)

- **Taxas em fração** nas tools novas: `0.105` = 10,5%. Tools legadas com sufixo `_pct` usam pontos percentuais (`10.5`). Converter na fronteira, sempre (ver `references/indicadores_macroeconomicos.md`).
- **Fluxo de caixa manda:** economia é caixa que sobra (ou deixa de sair), não lucro contábil. Declare se o fluxo é mensal/anual, nominal/real, antes/depois de imposto.
- **Premissa explícita ou não é cálculo:** taxa de desconto, horizonte, crescimento, inflação e custo de implantação entram no bloco de fontes.
- **Cenários, não ponto único:** base + estresse (pior premissa plausível) em decisão estrutural. Se a decisão muda no estresse, diga.
- Sátira fora de tabela e de cálculo, como sempre.

## Os cinco cálculos

### 1. Economia anual (`calcular_economia_anual`)

Quanto a decisão deixa no caixa por ano, já líquido dos custos recorrentes dela.

```text
economia_anual = (custo_atual_anual − custo_novo_anual) − custos_recorrentes_da_estrutura
```

Detalhe e exemplos em `references/economia_anual.md`. Economia bruta sem descontar contador extra, taxa, sistema e tempo de gestão é propaganda, não análise.

### 2. Payback (`analisar_investimento`)

Tempo até o investimento inicial se pagar com a economia/fluxo gerado.

```text
payback_simples   = investimento_inicial / economia_anual      [anos]
payback_descontado = menor T tal que Σ fluxo_t/(1+i)^t ≥ investimento_inicial
```

- Payback simples para triagem rápida; **descontado** para decisão (dinheiro futuro vale menos).
- Payback maior que o horizonte de validade da regra (ex.: transição da reforma) = risco declarado, não detalhe.

### 3. ROI (`analisar_investimento`)

Retorno sobre o capital imobilizado na decisão, no horizonte declarado.

```text
ROI_horizonte = (Σ fluxos_do_horizonte − investimento_inicial) / investimento_inicial
ROI_anualizado = (1 + ROI_horizonte)^(1/anos) − 1
```

ROI sem horizonte é número órfão: "ROI de 80%" em 1 ano e em 10 anos são decisões opostas.

### 4. VPL — valor presente líquido (`analisar_investimento`)

Traz os fluxos futuros a valor de hoje pela taxa de desconto (custo de oportunidade: CDI/Selic anualizados, custo de capital do negócio — declarar qual).

```text
VPL = −investimento_inicial + Σ fluxo_t / (1 + i)^t
```

- VPL > 0: a decisão cria valor acima do custo de oportunidade. VPL < 0: destrói — só se sustenta por motivo não financeiro declarado (risco, sucessão, conformidade).
- Sensibilidade obrigatória em decisão estrutural: VPL com taxa +2 p.p. e com economia −20%. Se vira sinal, a decisão é frágil e deve ser vendida como frágil.

### 5. Custo da inércia (`custo_da_inercia`)

Quanto custa **não** decidir: a economia perdida por mês/ano de espera, capitalizada.

```text
custo_inercia_periodo = economia_anual_perdida × (meses_de_espera / 12)
custo_inercia_capitalizado = economia_mensal × [((1+i)^n − 1) / i]   [n meses, i mensal]
```

Uso correto: dar urgência real a decisão já validada (L+E fechados). Uso proibido: pressionar decisão cuja base legal/doutrinária ainda está `[CONFIRMAR]` — inércia cara não transforma aposta em estratégia.

## Faturamento equivalente

Traduz economia em linguagem de vendas: quanto a empresa precisaria **faturar a mais** para gerar, na margem atual, o mesmo caixa que a economia gera sem vender nada.

```text
faturamento_equivalente = economia_anual / margem_liquida_sobre_faturamento
```

Exemplo aritmético (premissas fictícias): economia de R$ 60 mil/ano com margem líquida de 10% equivale a R$ 600 mil/ano de faturamento adicional. É a frase que faz o empresário entender por que planejamento tributário compete com o comercial — declare sempre a margem usada e sua origem (DRE, estimativa do usuário).

## Placar do caixa (`placar_do_caixa`)

Painel curto, mensal, na ordem do Dia do CFO. Não é DRE: é o placar de quem decide.

| Linha | Pergunta |
|---|---|
| Carga tributária efetiva | Tributos pagos ÷ faturamento do mês (e média 3 meses) |
| Economia capturada | Quanto das economias planejadas já virou caixa no mês/ano |
| Custo da inércia acumulado | O que a espera já custou nas decisões pendentes validadas |
| Colchão do split payment | Caixa reservado × retenção estimada do mês |
| Lucro distribuível coberto | Distribuição com cobertura contábil × distribuído de fato |
| Próxima decisão | A decisão de maior economia anual ainda não executada + dono/prazo |

Regra: placar sem decisão pendente nomeada é relatório; placar com dono e prazo é gestão.

## Guia do Engenheiro Econômico (roteiro de aplicação)

1. **Defina a decisão e a alternativa zero** (não fazer nada também é alternativa — precifique com `custo_da_inercia`).
2. **Feche L e E antes de A:** número sobre base legal não confirmada é ficção com casas decimais.
3. **Monte o fluxo:** investimento inicial, custos recorrentes, economia bruta, horizonte, taxa de desconto com fonte (BCB/data).
4. **Calcule os cinco:** economia anual, payback (simples e descontado), ROI com horizonte, VPL com sensibilidade, custo da inércia.
5. **Traduza:** faturamento equivalente + placar do caixa. Empresário decide em linguagem de caixa e de venda, não em sigla.
6. **Declare fragilidades:** premissa que, se errar, inverte a decisão; prazo de validade da regra; o que monitorar (gatilho de revisão).
7. **Feche com O:** dono, prazo, documento, mensagem de delegação e data de conferência do placar.

## Armadilhas clássicas

- Comparar economia nominal futura com custo presente sem descontar.
- Usar CDI diário como se fosse anual; somar IPCA mensal (ver `references/indicadores_macroeconomicos.md`).
- Confundir fração (`0.105`) com `_pct` legado (`10.5`) — erro de fator 100.
- Contar economia de tributo e esquecer o custo recorrente da estrutura que a gera.
- Payback calculado sobre regra em transição sem declarar o ano de validade.
- ROI sem horizonte; VPL sem taxa declarada; economia sem premissa.

## Etapa 5 (3.1) — tools expandidas
Regimes (`comparar_regimes_tributarios`), holding (`simular_holding`, sempre com Blindagem contra o CARF), leilão (`analisar_leilao`: propter rem/ITBI/comissão/desocupação só se informados), consórcio (`analisar_consorcio`: CET via TIR, contemplação incerta), valuation (`valuation_empresa`: múltiplos + DCF/Gordon, faixa — não é laudo nem garantia), vazamentos, cenários, capital de giro, patrimônio, PF×PJ, folha real, precificação e dashboard (`gerar_dashboard_caixa`, HTML sem CDN/Excel em `output/`). Taxas em fração; premissas em cada retorno.
