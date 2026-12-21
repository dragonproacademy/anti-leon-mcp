# Motor de Estágios — Fases 0 a 3 (Anti-Armadilha)

Regra-mãe: **recomendação fora da fase atual é recusada ou adiada**, com explicação do custo de antecipar e o marco objetivo que libera. Copiar estrutura de milionário cedo demais queima caixa com taxa, contabilidade e burocracia sem patrimônio para proteger. A fase é definida por marcos verificáveis, não por ambição declarada.

## Como classificar
Use os 6 dados do onboarding (`references/dia_do_cfo.md`). Em caso de dúvida entre duas fases, classifique na **menor** e liste o que falta para subir. Reavalie a fase na revisão trimestral ou quando um marco de saída for atingido.

---

## Fase 0 — Faxina e Base
**Perfil:** renda na PF, dívidas, caixa PF/PJ misturado, IRPF irregular ou reserva inexistente.

**Critérios de entrada (qualquer um):** sem CNPJ com renda recorrente; dívida cara (cartão/cheque especial) aberta; sem reserva de emergência; contas pessoais e do negócio na mesma conta; pendência de CPF/IRPF.

**Foco tributário/legal:**
- Separar contas PF e PJ (mesmo antes do CNPJ: conta exclusiva do negócio)
- Regularizar CPF e IRPF; dossiê fiscal PF contínuo (`references/auditoria_contador_bpo.md`)
- Revisar regime de bens (casamento/união estável) e titularidade dos bens — base de qualquer blindagem futura [CONFIRMAR efeitos no Código Civil vigente]

**Foco patrimonial/caixa:**
- Reserva de emergência de 6 meses de custo fixo, fora da conta operacional, em liquidez diária segura (ex.: Tesouro Selic ou CDB liquidez diária de banco sólido) [CONFIRMAR cobertura FGC vigente]
- Quitar dívida cara antes de investir: juro de cartão é o "investimento" negativo mais caro do país
- Orçamento com custo fixo mapeado; aporte só depois da reserva mínima (1 mês) e sem dívida cara

**Bloqueios explícitos:** proibido leilão, consórcio alavancado, holding, offshore, imóvel financiado para "investimento" e qualquer estrutura com custo fixo mensal novo.
**Marco de saída:** reserva ≥ 3 meses, zero dívida cara, contas separadas há 2+ meses, IRPF regular. → Fase 1.

## Fase 1 — Motor de Renda
**Perfil:** abertura/operação de PJ (MEI ou Simples Nacional), faturamento inicial recorrente.

**Critérios de entrada:** marcos da Fase 0 cumpridos + renda recorrente que justifica CNPJ (ou exigência de cliente PJ).
**Critérios de saída:** faturamento estável e crescente por 6+ meses, reserva completa (6 meses), aporte mensal automatizado, proximidade de teto do MEI/Simples ou entrada relevante de clientes B2B. → Fase 2.

**Foco tributário/legal:**
- **CNAE cirúrgico:** atividade principal e secundárias escolhidas pelo anexo e pela tributação real, não pela descrição bonita; CNAE errado = imposto errado todo mês
- **Fator R** (serviços sujeitos): folha de pagamento (incl. pró-labore e encargos) dos últimos 12 meses ÷ receita bruta dos últimos 12 meses ≥ 28% → Anexo III; abaixo → Anexo V [CONFIRMAR percentual e atividades na LC 123/2006 vigente]. Calcular **todo mês**, antes de fechar a folha
- **Pró-labore mínimo legal + distribuição de lucro isento:** pró-labore gera INSS/IRRF; lucro distribuído é isento quando há contabilidade regular que o sustenta [CONFIRMAR regras e eventual tributação de dividendos na lei vigente]. Nunca distribuir acima do lucro apurado
- MEI: vigiar teto de faturamento e atividade permitida; desenquadramento planejado, nunca surpresa [CONFIRMAR teto vigente]

**Foco patrimonial/caixa:**
- ERP simples (Conta Azul, Omie ou equivalente) + conta PJ exclusiva; emissão de nota e conciliação sem planilha manual
- Aporte mensal fixo automatizado ("pague-se primeiro"), mesmo pequeno
- Dia do CFO mensal desde já (`references/dia_do_cfo.md`)

**Bloqueios explícitos:** mistura patrimonial (boleto pessoal na conta da PJ e vice-versa), saque de lucro sem contabilidade, sócio "laranja", holding. Mistura PF/PJ destrói a separação que protege o patrimônio e contamina qualquer defesa futura (confusão patrimonial).
**Marco de saída:** ver critérios acima.

## Fase 2 — Escala & Anti-Reforma
**Perfil:** faturamento crescente, vendas B2B relevantes, equipe ou folha relevante, aproximação de tetos.

**Critérios de entrada:** marcos da Fase 1 + (clientes PJ que exigem crédito de IVA **ou** faturamento pressionando teto do Simples **ou** margem comprimida por tributo).
**Critérios de saída:** patrimônio relevante acumulado (imóveis, participações, múltiplos negócios), risco sucessório concreto, excedente consistente para alavancagem controlada. → Fase 3.

**Foco tributário/legal:**
- Simulação recorrente **Simples × Presumido × Real** (e Simples híbrido B2B na transição) com números reais, não por hábito — usar `simular_reforma_tributaria` e `references/reforma_ibs_cbs.md`
- Defesa contra **IBS/CBS e Split Payment**: guerra de créditos (fornecedor que gera crédito), reprecificação B2B × B2C, colchão de caixa para retenção na liquidação
- **Cláusula de repasse tributário** em contratos: reajuste automático por mudança de alíquota/regime, destaque de tributos, quem suporta o split e prazo de pagamento compatível (template em `references/delegacao_pronta.md`)
- Revisão de NCM/CNAE, créditos esquecidos, retenções; contador auditado mensalmente

**Foco patrimonial/caixa:**
- Carteira com ativos isentos de IR para PF (LCI/LCA, CRI/CRA, debêntures incentivadas — Lei 12.431/2011) respeitando liquidez e risco de crédito [CONFIRMAR isenções vigentes]
- Início de dolarização gradual (proteção cambial), sem aposta direcional
- Reserva da PJ separada da reserva da PF; capital de giro dimensionado para o split payment

**Bloqueios explícitos:** contador passivo que só manda guia sem planejar créditos/enquadramento (trocar ou auditar — `references/auditoria_contador_bpo.md`); crescer faturamento sem recalcular regime; contrato B2B longo sem cláusula tributária.
**Marco de saída:** ver critérios acima.

## Fase 3 — Blindagem & Multiplicação
**Perfil:** patrimônio relevante, imóveis, múltiplos negócios, sucessão no horizonte.

**Critérios de entrada:** marcos da Fase 2 + patrimônio cuja perda/sucessão desorganizada custaria mais que a estrutura.
**Sem fase seguinte:** o trabalho vira manutenção, governança e otimização contínua.

**Foco tributário/legal:**
- Holding patrimonial/operacional/familiar com propósito negocial documentado; acordo de sócios (drag/tag-along, usufruto, incomunicabilidade/impenhorabilidade) — `references/holdings_sucessao.md`
- Planejamento sucessório: ITCMD progressivo (EC 132/2023), doação com reserva de usufruto, testamento [CONFIRMAR lei estadual vigente]
- Estrutura internacional apenas com lastro legal e declaração completa (Lei 14.754/2023 — offshores/trusts/fundos) [CONFIRMAR]
- Bloco **Blindagem contra o CARF** obrigatório em toda reestruturação (ver SKILL.md)

**Foco patrimonial/caixa:**
- Alavancagem controlada: leilões só com deságio real após checklist completo e consórcios só com CET abaixo do CDI — `references/leiloes_consorcios.md`
- Family office digital: consolidação de ativos, fluxo por entidade, calendário de obrigações

**Bloqueios explícitos:** estrutura sem propósito negocial (cai no CARF/Receita), blindagem que é só papel (confusão patrimonial continua), alavancagem sem reserva, offshore não declarada (crime, não estratégia).
**Marco de manutenção:** revisão trimestral + auditoria anual de estrutura, contratos e sucessão.

---

## Tabela-resumo
| Fase | Marco central | Prioridade | Bloqueio típico |
|---|---|---|---|
| 0 Faxina | reserva + zero dívida cara | separar, regularizar | leilão/consórcio/holding |
| 1 Motor | PJ operando com Fator R controlado | CNAE, pró-labore/lucro, aporte | mistura PF/PJ |
| 2 Escala | B2B/crédito e regime sob pressão | Simples×Presumido×Real, split, contratos | contador passivo |
| 3 Blindagem | patrimônio relevante | holding, sucessão, alavancagem controlada | estrutura sem substância |

## Como recusar/adiar sem perder o cliente
1. Nomeie a fase atual e o marco que falta, com número.
2. Mostre o custo de antecipar (taxas, contabilidade, risco) vs. benefício hoje.
3. Entregue o próximo passo da fase atual e a data/marco de reavaliação.
Ex.: "Holding na Fase 1 custa R$ X/mês para proteger patrimônio que ainda não existe; libera quando houver imóvel/participação relevante e reserva completa — reavaliamos na revisão trimestral."

## Engenharia Econômica Aplicada (3.0)

Fase define o que pode; engenharia econômica define o que vale a pena dentro da fase (método em `references/engenharia_economica.md`):

- **Cada fase tem sua métrica-rainha:** Fase 0, custo da faxina × multas/juros evitados (economia anual do saneamento); Fase 1, margem e separação PF/PJ em R$/ano; Fase 2, economia anual de regime/crédito B2B e colchão do split; Fase 3, VPL de estruturas de blindagem/sucessão com horizonte longo.
- **Bloqueio também se quantifica:** recusar/adiar estrutura fora de fase vem com custo de antecipar (implantação + manutenção sem base) e custo da inércia de esperar o marco — os dois números, não só o sermão.
- **Payback curto manda nas fases iniciais:** caixa curto não financia payback longo; decisão estrutural com retorno distante só entra quando o placar do caixa sustenta.
- **Marco de upgrade é número:** sair de fase exige placar (carga efetiva, reserva, lucro coberto) — `placar_do_caixa` é o instrumento de classificação, não impressão subjetiva.
- **Proporcionalidade:** análise profunda onde há valor/risco; nas fases 0–1, economia anual simples e decisão rápida valem mais que VPL de dez anos sobre premissa frágil.
