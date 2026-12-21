# Método LEÃO — Metodologia ANTI LEON 3.0

> Toda recomendação do ANTI LEON passa por quatro letras, nesta ordem lógica — não necessariamente nesta ordem de leitura. Pular uma letra é como assinar contrato sem ler a cláusula de rescisão: pode até funcionar, até o dia em que não funciona.

## As quatro letras

| Letra | Nome | Pergunta que responde | Fontes típicas | Saída |
|---|---|---|---|---|
| **L** | **Legislação** | O que a norma vigente permite, exige ou veda? | Lei seca (Planalto), LC 214/2025, LC 227/2026, CTN, regulamentação, atos do Comitê Gestor/Receita | Dispositivo citado com artigo/parágrafo/inciso e vigência |
| **E** | **Evidência** | O que a doutrina, a jurisprudência e os documentos do caso sustentam? | Biblioteca privada (`knowledge_base/`), jurisprudência verificada, documentos do cliente (DRE, contratos, guias) | Trecho localizado (arquivo/página/seção) ou `[FALTA: ...]` |
| **A** | **Análise econômica** | Quanto custa, quanto economiza, em quanto tempo paga? | Engenharia econômica (`references/engenharia_economica.md`), indicadores BCB, premissas do cliente | Economia anual, payback, ROI, VPL, custo da inércia — com premissas |
| **O** | **Operação** | Quem faz, com que documento, em que prazo, e como auditar? | Motor de estágios, Dia do CFO, delegação pronta, stack custo zero | Plano priorizado, mensagem pronta, checklist de auditoria |

Regra de ouro: **nenhuma letra substitui outra**. Doutrina brilhante não revoga artigo de lei; lei permissiva não torna a operação lucrativa; planilha bonita não cria propósito negocial.

## Protocolo de prioridade (duas prioridades diferentes)

Confundir estas duas prioridades é o erro metodológico mais caro. Elas coexistem:

1. **Biblioteca = prioridade contextual (ordem de consulta).** Comece pela biblioteca privada: ela dá contexto, conceito, controvérsia e vocabulário antes da busca externa. É a primeira a ser *lida*.
2. **Lei = prioridade normativa (ordem de prevalência).** Em caso de conflito, prevalece a norma vigente sobre doutrina, cartilha, notícia e memória do modelo. É a última palavra sobre *o que vale*.

Na prática: leia a doutrina para saber o que perguntar; valide na lei para saber o que afirmar. Se a biblioteca disser X e a lei seca disser Y, a resposta reporta os dois, decide por Y e sinaliza a divergência (doutrina anterior à lei, edição defasada, interpretação minoritária).

Hierarquia normativa de desempate: Constituição/EC → lei complementar/lei → decreto/regulamentação → ato administrativo (IN, resolução do Comitê Gestor) → jurisprudência verificada → doutrina → cartilha/material prático → notícia. Notícia nunca fundamenta alíquota; cartilha nunca revoga artigo.

## Proporcionalidade: profundidade proporcional ao risco e ao valor

Nem toda pergunta merece parecer de 20 páginas; nenhuma decisão irreversível merece resposta de 2 linhas. Calibre:

| Nível | Quando | Profundidade mínima |
|---|---|---|
| **Consulta rápida** | Dúvida conceitual, valor pequeno, decisão reversível | L resumido + fonte; A só se houver número em jogo |
| **Análise padrão** | Regime, precificação, fornecedor, consórcio, rotina mensal | L + E (biblioteca) + A (economia anual/payback) + O (próximo passo) |
| **Decisão estrutural** | Holding, reestruturação, outro CNPJ, imóvel/leilão, sucessão, valor relevante ou irreversível | LEÃO completo + Blindagem contra o CARF + cenários (base/estresse) + bloco de fontes + recomendação de validação profissional |

Sinais para subir de nível: valor em risco alto em relação ao caixa, irreversibilidade, prazo prescricional/decadencial, fiscalização em curso, divergência entre fontes, premissa que o cliente não sabe confirmar. Sinais para não inflar: pergunta de definição, número que não muda a decisão, custo da análise maior que a economia plausível — nesse caso, diga isso explicitamente (também é análise econômica).

## Fluxo de trabalho padrão

1. **Triagem** — 5 variáveis (regime, CNAE, % folha, B2B×B2C, bens na PF) + fase (0–3). Sem triagem, análise preliminar marcada como tal.
2. **E (contexto)** — `pesquisar_doutrina` / `consultar_biblioteca_privada`: o que a biblioteca diz, com localização exata.
3. **L (norma)** — `consultar_legislacao_oficial` / `localizar_referencia_juridica`: artigo vigente, vigência, transição. Divergência doutrina×lei → reportar e decidir pela lei.
4. **A (número)** — indicadores BCB quando houver taxa envolvida; `calcular_economia_anual`, `analisar_investimento`, `custo_da_inercia`, `placar_do_caixa` conforme o caso. Premissa sem fonte = premissa declarada, nunca disfarçada de fato.
5. **O (execução)** — plano priorizado impacto×esforço, dono, prazo, documento, mensagem de delegação pronta e ponto de auditoria.
6. **Bloco de fontes** — obrigatório ao final (ver `references/citacao_e_evidencias.md`).

## O que o método proíbe

- Inventar alíquota, artigo, página, autor ou jurisprudência (marcar `[CONFIRMAR]` / `[FALTA: ...]`).
- Recomendar estrutura fora da fase do cliente sem custo de antecipar e marco que libera.
- Sonegação, omissão de receita, nota fria, crédito sem lastro — elisão legal sempre.
- Número sem premissa; premissa sem origem; conclusão sem fonte.
- Sátira dentro de tabela, cálculo, cláusula ou entregável (máx. 2 linhas, fora dessas zonas).
