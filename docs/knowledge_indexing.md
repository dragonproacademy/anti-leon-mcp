# Indexação da Base de Conhecimento (FTS5)

Como a busca doutrinária indexada funciona, quando reindexar e como diagnosticar problema — sem jamais tratar o índice como se fosse o acervo.

## Princípio: índice é derivado, acervo é verdade

- `knowledge_base/` é a fonte da verdade (preservação absoluta — `../references/integridade_acervo.md`).
- O índice de busca (SQLite **FTS5**, texto completo) é **derivado e descartável**: pode ser apagado e reconstruído a qualquer momento com `indexar_biblioteca_privada`, sem perda de conteúdo.
- Indexar **lê** o acervo e escreve fora dele. Nenhuma operação de índice edita, move ou apaga arquivo da biblioteca.
- Se busca e arquivo divergirem, o arquivo vence — e o índice se reconstrói.

## O que é indexado

- Textos dos arquivos do acervo (`.md`, `.txt` e texto extraível de `.pdf`, conforme suporte da tool), segmentados com a localização necessária para citar: **arquivo + página do marcador `<!-- página N -->` ou seção/capítulo**.
- Metadados de catálogo (título/autor/categoria quando disponíveis via `INDEX.md`/catálogo) para filtrar e referenciar.
- Notas "essencial", lei seca e materiais oficiais entram no mesmo índice; a categoria acompanha o resultado para o agente aplicar a prioridade correta (lei prevalece sobre cartilha/doutrina).

## Quando (re)indexar

| Situação | Ação |
|---|---|
| Primeira instalação / índice ausente | `indexar_biblioteca_privada` |
| Material novo entrou no acervo | Registrar no `INDEX.md` e reindexar |
| Migração concluída | Reindexar no destino (não confiar em índice migrado) |
| Busca retorna trecho que não existe mais / não encontra trecho conhecido | Verificar integridade e reindexar |
| Troca de versão do servidor com mudança de esquema do índice | Reindexar conforme notas da versão (`../CHANGELOG.md`) |

Reindexação é operação segura e repetível: na dúvida entre "será que o índice está velho?" e reindexar, reindexe.

## Qualidade da busca (expectativas honestas)

- FTS5 ranqueia por relevância textual; relevância textual não é autoridade doutrinária. Autor clássico e cartilha podem aparecer lado a lado — quem pondera é o protocolo (`../references/pesquisa_doutrinaria.md`) e a prioridade normativa.
- Termo exato encontra termo exato: sinônimos, vocabulário antigo e nome do instituto em outra época exigem buscas adicionais do agente.
- Ruído de conversão (OCR, hífen de quebra, tabela quebrada) pode esconder ocorrência real. Ausência de resultado não prova ausência no texto.
- Página citada é a do marcador do arquivo convertido, não necessariamente a da edição impressa.

## Diagnóstico rápido

1. **Nenhum resultado para termo conhecido:** índice ausente/velho → reindexar; conferir se o arquivo está no acervo (`catalogar_biblioteca_privada`).
2. **Resultado com arquivo/página inexistente:** índice de outra cópia do acervo → reindexar na cópia atual e verificar integridade.
3. **Resultados fracos/irrelevantes:** reformular termos (instituto + sinônimos + dispositivo), restringir por categoria/autor quando a tool permitir.
4. **Erro ao indexar um arquivo:** reportar arquivo e erro; não editar o arquivo do acervo para "fazer indexar" — problema se resolve no índice/conversor ou vira nota de limitação no `INDEX.md` com autorização do dono.
