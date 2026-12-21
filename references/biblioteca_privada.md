# Biblioteca Privada — Uso, Catálogo e Limites

> A biblioteca privada é o acervo local em `knowledge_base/`: livros convertidos integralmente para Markdown, materiais oficiais/práticos e lei seca, mais notas "essencial" originais. Ela é a **prioridade contextual** do Método LEÃO (primeira a consultar) — não a prioridade normativa (essa é da lei vigente). Ver `references/metodo_leao.md`.

## O que há no acervo (categorias)

| Categoria | Conteúdo | Uso no ANTI LEON | Versionamento |
|---|---|---|---|
| Livros integrais | Obras convertidas sem corte, com marcador `<!-- página N -->` (PDF) ou capítulos (EPUB) | Doutrina, conceito, controvérsia, fundamento | **Local apenas** (direitos autorais) |
| Materiais oficiais/práticos | Cartilhas Receita/SEBRAE/entidades | Cronograma e operação; simplificam — validar na lei | Local; citar órgão e data |
| Lei seca | Textos integrais de lei (públicos) | Validação normativa L do LEÃO | Público; pode versionar |
| Notas "essencial" | Síntese original do projeto sobre cada obra | Consulta rápida, mapa de onde aprofundar | Versionável (texto original) |
| `INDEX.md` | Inventário do acervo (obra, autor, arquivo, páginas, tamanho) | Ponto de partida e conferência de integridade | Versionável |

O inventário autoritativo é `knowledge_base/INDEX.md` + a tool `catalogar_biblioteca_privada`. Não afirme de memória quantos livros há, nem autor/edição/página sem consultar o catálogo ou o trecho.

## Ferramentas de conhecimento

| Tool | Para quê | Observação |
|---|---|---|
| `consultar_biblioteca_privada` | Busca legada por termo, trecho com arquivo e página/seção | Mantida por compatibilidade |
| `catalogar_biblioteca_privada` | Inventário: arquivos, categorias, tamanhos, páginas, presença de marcadores | Rode antes de afirmar o que o acervo contém |
| `indexar_biblioteca_privada` | (Re)constrói o índice de busca (FTS5) a partir dos arquivos | Índice é derivado; nunca edita o acervo |
| `pesquisar_doutrina` | Busca doutrinária ranqueada no índice, com localização do trecho | Retorna trecho + arquivo + página/seção |
| `localizar_referencia_juridica` | Localiza dispositivo (artigo/parágrafo) em lei seca/biblioteca | Para validar citação antes de afirmar |
| `cruzar_doutrina_legislacao` | Confronta o que a doutrina diz com o texto legal vigente | Divergência é reportada, lei prevalece |
| `verificar_integridade_biblioteca` | Confere inventário × arquivos (faltantes, alterados, hashes) | Ver `references/integridade_acervo.md` |
| `gerar_referencias_bibliograficas` | Monta referências das obras efetivamente consultadas | Só obra consultada entra; nada de bibliografia decorativa |

## Como consultar bem

1. **Comece pelo conceito, não pela frase pronta.** Busque o instituto (`propósito negocial`, `desconsideração`, `não cumulatividade`) e sinônimos; doutrina antiga usa vocabulário antigo.
2. **Leia o entorno do trecho.** Um parágrafo fora do capítulo inverte sentido. Página/seção servem para voltar ao contexto.
3. **Confira a data da obra.** Doutrina anterior à EC 132/2023 ou à LC 214/2025 descreve outro sistema; use para conceito, não para alíquota/regra atual.
4. **Cruze com a lei.** Toda afirmação normativa nascida na biblioteca passa por `consultar_legislacao_oficial` ou pela lei seca local antes de virar recomendação.
5. **Cite com localização.** Arquivo + página (marcador) ou seção/capítulo. Sem localização verificável, não cite — marque `[CONFIRMAR]`.

## Limites honestos

- **Busca não é leitura.** Trecho recuperado prova que o texto existe naquele ponto; não prova que o autor defende aquela tese no conjunto da obra.
- **Página do marcador ≠ página impressa**, necessariamente: é a página do PDF convertido. Cite como "página do arquivo convertido" quando a precisão importar; nunca invente página da edição impressa.
- **OCR/conversão tem ruído.** Páginas sem texto, tabelas quebradas e hífens de quebra de linha existem e estão registrados no `INDEX.md`. Número crítico vindo de trecho convertido deve ser conferido na fonte.
- **Acervo não é oráculo.** Ausência de resultado significa "não localizado neste acervo com estes termos" — nunca "a doutrina não trata disso".
- **Privacidade:** trechos recuperados podem ser enviados ao provedor do modelo que opera o agente. Ver `docs/knowledge_privacy.md`. Não coloque no acervo documento de cliente que não possa circular nesse fluxo sem decisão consciente.

## Direitos autorais

Livros integrais ficam **somente na máquina local**; não são publicados, enviados a terceiros nem versionados em repositório público. O que pode circular: notas originais ("essencial"), lei seca (texto público), referências bibliográficas e citações curtas com atribuição para fins de estudo/análise. Ver `docs/knowledge_privacy.md` e `references/integridade_acervo.md`.

## Etapa 5 (3.1) — semântico e OCR
`pesquisar_semantico`: TF-IDF/cosseno local (stdlib) sobre o índice FTS5 — similaridade lexical ponderada, **não** embedding neural; citação localizada igual à busca textual. `status_ocr_local`/`extrair_texto_ocr`: OCR opcional que exige tesseract/pytesseract/renderização instalados pelo usuário; sem eles, indisponível com instrução e nenhum texto inventado para PDF escaneado.
