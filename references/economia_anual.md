# Economia Anual — Definição, Cálculo e Leitura

> A economia anual é a unidade oficial de comparação do ANTI LEON: regimes, estruturas, fornecedores, consórcios e rotinas se comparam em **reais de caixa por ano**, líquidos dos custos de manter a decisão de pé. Tool: `calcular_economia_anual`.

## Definição

```text
economia_anual = custo_total_atual_anual − custo_total_novo_anual
custo_total_anual = tributos + taxas + serviços recorrentes + custo de capital imobilizado + tempo de gestão valorado
```

- **Caixa, não contábil:** entra o que sai (ou deixa de sair) da conta. Depreciação e provisão só entram se afetarem caixa/tributo no período.
- **Líquida, sempre:** se a estrutura nova exige contador adicional, sistema, taxa de manutenção ou horas de gestão, isso é custo dela e abate a economia.
- **Ano típico declarado:** se o primeiro ano tem custo de implantação, ele é investimento inicial (entra em payback/VPL), não custo recorrente — mas deve aparecer na análise, não sumir.

## Componentes típicos por tipo de decisão

| Decisão | Economia bruta típica | Custos recorrentes a abater |
|---|---|---|
| Troca de regime / Simples híbrido | Diferença de tributo sobre o faturamento + crédito aproveitado | Contabilidade adicional, apuração assistida, sistemas |
| Holding patrimonial | Tributo sobre locação/ganho na PJ × PF, ITCMD planejado × inventário | Contador da holding, taxas, atas/registros, gestão |
| Fornecedor com crédito (IVA) | Crédito de IBS/CBS recuperado | Diferença de preço do fornecedor, logística |
| Consórcio × financiamento | Juros evitados | Taxa de administração, fundo de reserva, custo de espera (aluguel) |
| Rotina custo zero | Honorário evitado onde a lei dispensa | Tempo do dono valorado, risco de erro sem revisão |
| Renegociação de dívida/tarifa | Juros/tarifas evitados | Taxas de renegociação, garantias exigidas |

## Como calcular sem se enganar

1. **Mesma base de comparação:** mesmo faturamento, mesmo período, mesma inflação. Comparar ano de faturamento alto no cenário novo com ano fraco no atual é maquiagem.
2. **Alíquota é premissa com fonte:** regime atual e novo com alíquota efetiva calculada (tributo ÷ base), não alíquota de tabela solta. Alíquota-padrão de referência da reforma é cenário, não promessa — declare ano e transição.
3. **Crédito só conta se aproveitável:** crédito de IBS/CBS exige documento idôneo, recolhimento confirmado e saída tributada para absorver; crédito acumulado sem uso é estoque, não economia do ano.
4. **Folha não gera crédito no IVA:** em simulação de reforma, folha entra como custo sem crédito — peso da folha muda a economia de sinal.
5. **Tempo do dono tem preço:** hora de gestão consumida pela estrutura × valor-hora declarado. Estrutura "grátis" que come 10 h/mês do dono não é grátis.
6. **Efeito de segunda ordem declarado:** mudar regime pode afetar preço B2B (crédito do cliente), Fator R, pró-labore e distribuição. Se não quantificou, liste como efeito não quantificado.

## Leitura e decisão

- **Economia anual positiva e payback curto** dentro da validade da regra: executar, com O (dono/prazo) e placar.
- **Positiva, mas payback longo ou regra em transição:** cenários por ano (ex.: 2027 CBS × IVA cheio) e gatilho de revisão; não extrapolar o ano 1 para sempre.
- **Negativa:** a decisão só se sustenta por motivo não financeiro explicitado (sucessão, risco, conformidade, crédito B2B) — e o custo anual dessa escolha fica registrado no placar do caixa.
- **Perto de zero:** proporcionalidade manda — se a economia anual é menor que o custo de implantar/auditar, a recomendação é não mexer e revisitar no gatilho certo.

## Exemplo aritmético (premissas fictícias, só para ilustrar o método)

Empresa com faturamento de R$ 100 mil/mês. Cenário atual: tributo efetivo de 11,33% sobre o faturamento. Cenário novo (premissa declarada): imposto líquido de IVA de R$ 7.800/mês já descontado o crédito dos insumos, mais R$ 600/mês de contabilidade adicional.

```text
custo_atual_anual = 100.000 × 0,1133 × 12          = R$ 135.960
custo_novo_anual  = (7.800 + 600) × 12             = R$ 100.800
economia_anual    = 135.960 − 100.800              = R$ 35.160/ano
```

Com margem líquida de 10% sobre o faturamento, o faturamento equivalente é R$ 351.600/ano (ver `references/engenharia_economica.md`). Os números acima são ilustração de método: alíquota efetiva real sai da apuração do caso e da lei vigente no ano da operação.

## Relação com as outras métricas

Economia anual alimenta payback, ROI, VPL e custo da inércia (`references/engenharia_economica.md`). Se a economia anual está errada, todas as outras herdam o erro com aparência de precisão — por isso ela carrega o bloco de fontes e premissas mais detalhado da análise.
