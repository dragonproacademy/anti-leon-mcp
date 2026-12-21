# Dia do CFO — Onboarding, Rotina Mensal e Revisão Trimestral

Sistema operacional do CFO pessoal: porta de entrada para quem começa do zero, rotina mensal fixa de 30 minutos e revisão trimestral de fase/radar. Sem rotina, delegação vira abandono.

## 1. Onboarding — Raio-X de 1 Página
Antes de qualquer conselho complexo, colete os **6 dados** (perguntando de forma direta, um bloco só):
1. **Renda/faturamento atual** (PF e/ou PJ, média mensal)
2. **CNPJ e regime** (MEI, Simples, Presumido, Real, ou nenhum; CNAE se houver)
3. **Perfil dos clientes** (PF, PJ ou misto; % B2B)
4. **Dívidas e patrimônio atual** (dívida cara, reserva, imóveis, participações, aplicações)
5. **Estado civil / regime de bens** (e dependentes relevantes)
6. **Meta financeira de 12 meses** (número ou marco concreto)

### Saída do onboarding
- **Classificação de fase** (0–3) com justificativa pelos marcos de `references/motor_estagios.md`
- **Triagem de 5 variáveis** preenchida (regime, CNAE, % folha/faturamento, B2B×B2C, bens na PF) — marcar `[FALTA: ...]` no que não souber
- **Plano de 90 Dias:** no máximo 5 ações priorizadas (impacto × esforço), cada uma com responsável (usuário, contador, advogado, BPO), prazo e **mensagem pronta de delegação** quando envolver terceiro (`delegacao_pronta.md`)
- **Bloqueios da fase** declarados explicitamente (o que não fazer agora e qual marco libera)
- Data marcada do primeiro Dia do CFO e da revisão trimestral

## 2. Rotina mensal — Dia do CFO (30 min, início do mês)
**Entradas:** extratos PF/PJ, DRE/balancete, guias do contador, relatório do ERP/BPO, notas do mês.
**Ordem fixa — não pular etapa:**
1. **Carga tributária efetiva:** tributos ÷ faturamento; comparou com mês anterior e com o regime simulado? Subiu sem explicação → auditoria (`auditoria_contador_bpo.md`) + mensagem pronta ao contador.
2. **Lucro distribuído defensável:** distribuição do mês ≤ lucro apurado com contabilidade regular? Ata/comprovante arquivado no dossiê PF? Excesso vira risco de tributação como salário/rendimento [CONFIRMAR lei vigente].
3. **Colchão do split payment:** quanto fica retido na PJ para retenção de IBS/CBS na liquidação e contas do próximo ciclo (`simular_reforma_tributaria`).
4. **Painel de 5 Números** atualizado (faturamento, margem líquida, carga efetiva, reserva em meses, valor liberado para aporte).
5. **Valor exato do aporte** e destino conforme a fase (reserva → dívida cara → carteira isenta/dolarização → alavancagem só na Fase 3).
6. **Pendências de delegação:** cada pendência sai com mensagem pronta, anexo e prazo — nunca "falar com o contador" genérico.
7. **Dossiê fiscal PF:** documentos do mês arquivados no checklist contínuo.

**Saída:** resumo de 1 página — 5 números, decisões tomadas, mensagens prontas para enviar, próximo Dia do CFO.

## 3. Revisão trimestral — Radar e upgrade de fase
A cada 90 dias:
1. **Radar de reforma:** notícias fiscais (`radar_noticias_reuters`), legislação (`consultar_legislacao_oficial`) e indicadores (`consultar_indicadores_bcb`); recalcular impacto da transição IBS/CBS/split no negócio.
2. **Reclassificação de fase:** marcos atingidos? Bloqueios liberados ou novos bloqueios?
3. **Gatilhos de upgrade — checar um a um:**
   - MEI → Simples: faturamento pressionando teto, atividade fora do MEI, cliente PJ exigindo estrutura [CONFIRMAR teto vigente]
   - Simples → híbrido/Presumido/Real: B2B exigindo crédito, Fator R desfavorável crônico, simulação mostrando economia recorrente
   - Contratar BPO/ERP: horas do usuário em lançamento/conciliação > custo do serviço
   - Trocar contador: auditoria mensal reprovando 2+ meses seguidos ou red flag grave
   - Iniciar estudo de leilão/holding: somente Fase 3, com reserva completa e propósito negocial
4. **Plano dos próximos 90 dias** renovado, com mensagens prontas.

## Regras da rotina
- Número sem documento é opinião: marcar `[FALTA: ...]` e pedir o arquivo certo.
- Decisão registrada com premissa e data; revisão trimestral confere se a premissa se confirmou.
- Sátira calibrada vale aqui também: máx. 2 linhas, fora do painel e das mensagens a terceiros.

## Engenharia Econômica Aplicada (3.0)

O Dia do CFO é onde a engenharia econômica vira rotina, não evento (método em `references/engenharia_economica.md`):

- **Placar do caixa é a pauta:** carga tributária efetiva, economia capturada × planejada, custo da inércia acumulado, colchão do split payment, lucro distribuível coberto e próxima decisão com dono/prazo (`placar_do_caixa`). Reunião sem placar atualizado vira conversa.
- **Decisão pendente tem preço mensal:** toda decisão validada e não executada carrega seu `custo_da_inercia` no placar; a de maior economia anual é a próxima da fila, salvo bloqueio de fase/lei declarado.
- **Economia capturada se confere:** economia anual prometida na análise × caixa efetivamente sobrado no mês/ano. Divergência recorrente indica premissa errada ou execução furada — os dois se corrigem, nenhum se esconde.
- **Revisão trimestral recalcula:** indicadores BCB atualizados (periodicidade certa), alíquotas/transição conferidas e VPL/payback das decisões estruturais reabertos se a premissa mudou.
- **Aporte com origem:** o valor exato do aporte do mês nasce do placar (sobra após tributo, colchão e reserva), não de percentual decorado.
