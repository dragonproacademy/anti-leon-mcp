# Base de Conhecimento (`knowledge_base/`)

Documentação da biblioteca privada do ANTI LEON: o que ela é, como está organizada e como é consultada. Regras de preservação em `../references/integridade_acervo.md`; privacidade em `knowledge_privacy.md`; indexação em `knowledge_indexing.md`.

## O que é

Acervo **local** de textos em Markdown (e eventualmente `.txt`/`.pdf`) que fundamenta a letra **E (Evidência)** do Método LEÃO. É a **prioridade contextual** da metodologia — primeira fonte consultada — sem prevalecer sobre a lei vigente (**prioridade normativa**). Ver `../references/metodo_leao.md` e `../references/biblioteca_privada.md`.

## Categorias de conteúdo

| Categoria | Descrição | Origem | Pode versionar/publicar? |
|---|---|---|---|
| Livros integrais | Obras convertidas sem corte; PDFs com marcador `<!-- página N -->` por página, EPUBs por capítulos na ordem do spine | Arquivos fornecidos pelo dono | **Não** — direitos autorais; somente local |
| Materiais oficiais/práticos | Cartilhas e guias de órgãos/entidades (Receita, SEBRAE, federações) | Publicações oficiais/práticas | Não por padrão; citar órgão/data e validar na lei |
| Lei seca | Textos integrais de lei | Portal do Planalto (texto público) | Sim (texto público) |
| Notas "essencial" (`essencial-*.md`) | Síntese original do projeto sobre cada obra/tema, com mapa de aprofundamento | Autoria do projeto | Sim (texto original) |
| `INDEX.md` | Inventário humano do acervo | Autoria do projeto | Sim |

O inventário autoritativo (obras, autores, arquivos, páginas, tamanhos, páginas sem texto na conversão) é `knowledge_base/INDEX.md`, complementado em tempo de consulta por `catalogar_biblioteca_privada`. Não documente de memória contagens/autores: consulte o inventário.

## Convenções de arquivo

- Nomes em minúsculas com hífens, indicando obra e autor quando aplicável (ex.: padrão `tema-autor.md` já usado no acervo). **Não renomear arquivos existentes** para "padronizar" — preservação absoluta; convenção vale para entradas novas.
- Marcador de página nos convertidos de PDF: `<!-- página N -->`, onde N é a página **do arquivo convertido**, não necessariamente a página impressa da edição. Citações devem deixar isso claro quando a precisão importar.
- Páginas sem texto extraível na conversão são registradas no `INDEX.md`; ausência de texto não significa página em branco na obra original (pode ser imagem/escaneamento).

## Como é consultada

| Tool | Papel |
|---|---|
| `consultar_biblioteca_privada` | Busca legada por termo; trecho com arquivo e página/seção |
| `catalogar_biblioteca_privada` | Inventário de máquina (arquivos, categorias, tamanhos, marcadores) |
| `indexar_biblioteca_privada` | (Re)constrói o índice FTS5 derivado — nunca altera o acervo |
| `pesquisar_doutrina` | Busca doutrinária ranqueada com localização do trecho |
| `localizar_referencia_juridica` | Localiza dispositivo legal (artigo/parágrafo) no acervo/lei seca |
| `cruzar_doutrina_legislacao` | Confronta afirmação doutrinária com o texto legal vigente |
| `verificar_integridade_biblioteca` | Inventário × arquivos: faltantes, tamanhos, hashes, marcadores |
| `gerar_referencias_bibliograficas` | Referências apenas das obras efetivamente consultadas |

Protocolo de pesquisa e leitura crítica: `../references/pesquisa_doutrinaria.md`. Regras de citação e bloco de fontes: `../references/citacao_e_evidencias.md`.

## Entrada de material novo

1. Copie o arquivo para `knowledge_base/` (nunca mova o único original sem backup — ver `backup_restore.md`).
2. Registre no `INDEX.md`: título, autor, arquivo, páginas, tamanho, origem e data de entrada. Sem registro, o material não existe para a metodologia.
3. Se for obra protegida, marque como local-only e crie, se útil, uma nota `essencial-*.md` original para consulta rápida versionável.
4. Reindexe (`indexar_biblioteca_privada`) e rode `verificar_integridade_biblioteca`.
5. Atualize o backup do acervo.

## Limites

- Busca recupera trecho; não substitui leitura do capítulo nem garante que a tese do autor seja aquela fora de contexto.
- Conversão tem ruído (OCR, tabelas, hífens). Número crítico vindo de trecho convertido se confere na fonte.
- Doutrina tem data: obra anterior à norma vigente vale como conceito/histórico, não como regra atual.
- Ausência de resultado = "não localizado neste acervo com estes termos", nunca prova de inexistência doutrinária.
