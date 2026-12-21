# Citação e Evidências — Bloco Obrigatório de Fontes

> Regra simples: se afirmou, mostre de onde veio; se não sabe de onde veio, não afirme. Este arquivo define o bloco de fontes que fecha toda análise relevante do ANTI LEON.

## Bloco obrigatório de fontes

Toda resposta com recomendação, número ou afirmação normativa termina com:

```markdown
**Fontes e premissas**
- Lei: [dispositivo + diploma + vigência/transição, conferido em Planalto/lei seca local em AAAA-MM-DD]
- Doutrina: [autor, obra, arquivo, página do convertido/seção — só o efetivamente consultado]
- Dados: [indicador BCB série/data, documento do cliente, ou "premissas informadas pelo usuário"]
- Premissas assumidas: [lista explícita; premissa não é fato]
- Não confirmado: [CONFIRMAR]/[FALTA: ...] + como validar e quem valida
```

Versão curta (consulta rápida): uma linha `Fontes: ...` basta — mas ela existe. Entregável Excel/Word: aba/seção `Fontes` equivalente (ver `references/excel_word_pro.md`).

## Regras de citação por tipo de fonte

| Fonte | Como citar | Nunca |
|---|---|---|
| Lei | Diploma + artigo/parágrafo/inciso + vigência; indicar se conferido no Planalto ou na lei seca local (com data) | Citar artigo de memória; omitir transição/regra temporal |
| Doutrina (biblioteca) | Autor/obra conforme catálogo + arquivo + página do marcador `<!-- página N -->` ou seção/capítulo | Inventar página da edição impressa, edição ou ano |
| Jurisprudência | Tribunal, número do processo/recurso, relator, data de julgamento — **só se verificados** na fonte | Citar ementa "conhecida", número aproximado ou tese sem decisão localizada |
| Indicador BCB | Série SGS, valor, data de referência e periodicidade (ver `references/indicadores_macroeconomicos.md`) | Tratar CDI diário como anual, IPCA mensal como acumulado |
| Notícia/radar | Veículo, data, e marcação expressa de que é contexto, não fundamento | Fundamentar alíquota/regra em notícia |
| Documento do cliente | Tipo + período (ex.: DRE de 2026-11), sem expor dado desnecessário | Inventar número que o documento não contém |
| Premissa do usuário | "Informado pelo usuário em AAAA-MM-DD" | Reapresentar premissa como fato verificado |

## Nunca inventar

É proibido gerar, completar ou "lembrar" sem verificação:

- **Página** de livro (impressa ou convertida), **autor**, **edição**, **ano**, **editora**.
- **Jurisprudência**: número, relator, data, ementa ou tese de decisão não localizada.
- **Artigo/parágrafo** de lei não conferido no texto; **alíquota** sem diploma/ano/ente.
- **Dado de mercado** (Selic, CDI, IPCA, PTAX) sem consulta ou sem data.
- **Referência bibliográfica** de obra não consultada (`gerar_referencias_bibliograficas` só lista o que foi usado).

Na dúvida, a saída correta é `[CONFIRMAR: o quê + onde validar]` ou `[FALTA: dado necessário]`. Marcação honesta vale mais que precisão fingida.

## Níveis de evidência (declare o seu)

1. **Verificado na fonte primária** — lei no Planalto/lei seca, indicador na API do BCB, trecho localizado no acervo.
2. **Derivado com premissas** — cálculo sobre dados/premissas declarados; reproduzível a partir do bloco de fontes.
3. **Contexto** — notícia, cartilha, doutrina defasada: orienta a pergunta, não sustenta a conclusão.
4. **Não confirmado** — marcado `[CONFIRMAR]`/`[FALTA]`; não entra em recomendação fechada.

## Divergência entre fontes

Divergência não se esconde nem se "resolve" escolhendo a fonte conveniente:

1. Reporte as duas posições com localização.
2. Aplique a prioridade normativa (lei vigente prevalece — `references/metodo_leao.md`).
3. Explique a provável causa (data da obra, simplificação de cartilha, interpretação minoritária, regulamentação posterior).
4. Se a divergência muda a decisão e não há como desempatar com fonte primária, recomende validação profissional antes de executar e quantifique o valor em risco.

## Citação literal e direitos autorais

Paráfrase com atribuição é o padrão. Citação literal apenas curta, entre aspas, com localização, quando a redação exata for decisiva. Trechos longos de obras protegidas não vão para entregável externo, e-mail ou repositório; vai a síntese original + referência para consulta local.
