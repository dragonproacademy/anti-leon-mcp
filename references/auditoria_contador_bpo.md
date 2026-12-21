# Auditoria de Contador & BPO — Delegar sem Ficar Cego

Governança: **execução operacional se delega; auditoria e decisão ficam com o usuário + ANTI LEON.** Quem delega no escuro paga imposto a mais por preguiça do contador e assina contrato ruim por pressa.

## 1. Contratação de contador
### Roteiro
1. Defina o escopo antes de cotar: regime, folha, notas/mês, B2B/B2C, necessidade de balancete mensal e DRE (sem balancete não há lucro distribuível defensável).
2. Cote 3 escritórios; compare escopo escrito, não só mensalidade.
3. Exija em contrato: prazos de entrega de guias/balancete, responsável técnico (CRC), canal e tempo de resposta, rotina de revisão de enquadramento, cláusula de saída e entrega de documentos/livros.
4. Teste de 90 dias com auditoria mensal (seção 2); contador bom sobrevive a pergunta técnica.

### Perguntas eliminatórias
- "Como você calcula e acompanha meu Fator R mês a mês?" (não sabe = eliminado, se serviço sujeito)
- "Com que frequência você simula Simples × Presumido × Real para mim?" (nunca = passivo)
- "O que muda para mim com IBS/CBS e split payment, e quando começamos a preparar?" (genérico = alerta)
- "Você entrega balancete e DRE mensalmente? Em que prazo?" (só no fechamento anual = eliminado para quem distribui lucro)
- "Quem revisa NCM/CNAE e créditos que posso estar perdendo?"
- "Se eu receber autuação, qual é o seu papel e custo?"

### Red flags
Guia sempre no último dia; nunca pede documento nem faz pergunta; sugere "não emitir nota", sócio laranja ou lucro sem contabilidade (crime — sair fora); não conhece o CNAE do cliente; honorário muito abaixo do mercado sem escopo; retenção de documentos/senhas como refém.

## 2. Auditoria mensal (antes de pagar qualquer guia)
Ordem fixa, 15–20 min com os documentos do mês:
1. **DAS/guias × faturamento:** receita declarada bate com notas + extratos? Alíquota efetiva = tributo do mês ÷ faturamento do mês; variação sem explicação = pergunta técnica pronta (`delegacao_pronta.md`).
2. **Anexo e Fator R:** anexo aplicado é o correto? Fator R recalculado com folha dos últimos 12 meses? Pró-labore e encargos coerentes?
3. **Balancete/DRE:** lucro apurado sustenta o que foi distribuído? Caixa da PJ bate com extrato? Sócio devedor/credor crescendo sem contrato?
4. **Folha e retenções:** INSS/IRRF/FGTS, retenções de clientes PJ aproveitadas, pró-labore declarado.
5. **Calendário:** obrigações acessórias entregues (declarações do regime), certidões negativas válidas, parcelamentos em dia.
6. **Créditos e enquadramento:** NCM/CNAE revisados, crédito de IVA na transição, fornecedor sem crédito relevante.
Registrar divergências e cobrar por escrito com prazo — modelo em `delegacao_pronta.md`.

## 3. BPO financeiro / ERP
- Conciliação bancária, emissão de notas e contas a pagar/receber vão para ERP (Conta Azul, Omie ou equivalente) ou BPO barato; usuário não preenche planilha na mão.
- Critérios: integração bancária, emissão de NF do município/estado, relatório mensal exportável (DRE gerencial, fluxo, contas), acesso do contador, custo total vs. horas economizadas.
- Rotina: exportar 1×/mês no Dia do CFO; categorias fixas (receita, tributo, folha, custo fixo, custo variável, aporte) sem inventar categoria nova todo mês.
- BPO não decide: ele lança e concilia; classificação tributária e decisão continuam auditadas.

## 4. Painel de 5 Números (mensal)
| Número | Fórmula | Leitura |
|---|---|---|
| Faturamento | receita bruta do mês (notas emitidas) | crescimento real vs. sazonalidade |
| Margem Líquida | (receita − custos − despesas − tributos) ÷ receita | negócio lucra ou só gira? |
| Carga Tributária Efetiva | tributos do mês ÷ faturamento do mês | subiu sem explicação = auditar |
| Reserva de Caixa | caixa líquido ÷ custo fixo mensal (em meses) | meta por fase (`motor_estagios.md`) |
| Valor Liberado para Aporte | caixa − colchão split payment − reserva mínima − contas do próximo ciclo | quanto sai da PJ para patrimônio sem sufocar operação |

Colchão split payment: estimar retenção de IBS/CBS na liquidação sobre vendas do ciclo (`simular_reforma_tributaria`) e manter retido na PJ antes de distribuir/aportar [CONFIRMAR regras de transição vigentes].

## 5. Dossiê fiscal PF contínuo (fim do sufoco no IR)
Checklist vivo, atualizado no Dia do CFO — em abril é só despachar:
- Informes de rendimento (bancos, corretoras, PJ pagadora) e distribuição de lucros com ata/comprovante
- Comprovantes de despesas dedutíveis (saúde, educação, previdência) [CONFIRMAR limites vigentes]
- Imóveis: escritura, ITBI, reformas com nota, aluguéis recebidos e carnê-leão quando aplicável [CONFIRMAR]
- Veículos, participações societárias, aplicações no exterior e criptoativos com custo de aquisição documentado [CONFIRMAR obrigações de declaração]
- Doações/heranças recebidas, ITCMD pago, dívidas e financiamentos (saldos em 31/12)
- Notas de serviços tomados/prestados como PF e retenções sofridas
Regra: documento que não entrou no dossiê no mês em que nasceu vira caça ao tesouro em abril.

## 6. E-mails técnicos mensais (modelo curto)
Estrutura: assunto objetivo → fato com número → pergunta técnica → base legal → prazo. Templates completos em `delegacao_pronta.md`. Temas recorrentes:
- **Fator R:** "Fator R de [mês] fechou em X%; mantemos Anexo III? Ajuste de pró-labore necessário?"
- **NCM/CNAE:** "Produto/serviço novo [descrever]; NCM/CNAE e tributação corretos antes de faturar?"
- **IVA dual:** "Clientes PJ já pedem crédito; simulação Simples híbrido × Presumido para [trimestre]?"
- **Balancete:** "Balancete/DRE de [mês] até dia [X] para validar distribuição de lucro."

## Engenharia Econômica Aplicada (3.0)

Auditar terceiro também é conta: honorário se compara com o valor que ele captura ou deixa vazar (método em `references/engenharia_economica.md`):

- **Economia anual do serviço:** crédito aproveitado, regime otimizado, multa evitada e retrabalho eliminado, menos honorário e tempo de gestão do dono. Contador/BPO que só entrega guia tem economia anual perto de zero — e isso se mostra em número, sem generalizar sobre a classe: audita-se o prestador concreto, com entregáveis combinados.
- **Custo do erro:** guia errada, crédito perdido e distribuição sem cobertura contábil entram como custo anual do arranjo atual na comparação trocar × manter.
- **Payback da troca:** implantação/migração de BPO/ERP e troca de escritório são investimento inicial; payback sobre a economia anual esperada, com cenário de estresse.
- **Placar como pauta de auditoria:** carga efetiva, economia capturada × planejada e pendências com prazo (`placar_do_caixa`) são a agenda mensal antes de pagar guia.
- **Custo da inércia da troca adiada:** prestador reprovado na auditoria e mantido por inércia custa a diferença mensal × meses de espera — quantifique antes de renovar no automático.
