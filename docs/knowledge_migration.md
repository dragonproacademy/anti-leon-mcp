# Migração da Base de Conhecimento

Como mover a biblioteca privada (`knowledge_base/`) de máquina, pasta ou formato **sem perder um arquivo**. Princípio regente: preservação absoluta (`../references/integridade_acervo.md`) — migração é **cópia verificada**, nunca mudança no escuro.

## Regras

1. **A origem permanece intacta** até a cópia de destino passar integralmente na verificação e o dono declarar o destino como oficial. Nada de `mv` do acervo como método de migração.
2. **Backup antes de migrar**, mesmo que a migração pareça trivial (ver `backup_restore.md`).
3. **Índice não migra como verdade:** o índice FTS5 é derivado; no destino, reconstrói-se com `indexar_biblioteca_privada`. Migrar índice velho sem reindexar gera busca fantasma (trecho de arquivo que mudou de lugar).
4. **Cache de leis é reconstruível** (`cache/`), mas pode acompanhar a cópia para operação offline imediata; ele não substitui o acervo.
5. **Direitos autorais viajam com os arquivos:** livro integral continua local-only no destino; migração não é publicação nem compartilhamento.

## Procedimento (mudança de máquina/pasta)

1. **Inventarie a origem:** `catalogar_biblioteca_privada` + `verificar_integridade_biblioteca`; gere/atualize o manifesto de hashes (SHA-256) de todos os arquivos.
2. **Copie** a pasta inteira para o destino por meio que preserve bytes (cópia de arquivos, `rsync` sem transformações, arquivo compactado). Evite sincronização que converta fim de linha ou "otimize" arquivos.
3. **Verifique o destino:** contagem de arquivos, tamanhos e hashes idênticos aos do manifesto; `INDEX.md` presente; marcadores de página presentes nos convertidos.
4. **Reindexe no destino** e faça buscas de controle (termos conhecidos com resultado esperado e localização conferida).
5. **Teste as tools** no destino: catálogo, pesquisa doutrinária, integridade, consulta legada.
6. **Só então** o dono declara o destino oficial. A origem vira backup até decisão expressa de descarte — descarte nunca é automático nem feito por agente sem ordem específica.

## Migração de formato (ex.: novo conversor, nova estrutura)

- Formato novo nasce **ao lado** do atual (pasta/arquivos novos), nunca por cima dos convertidos existentes.
- Converta uma obra-piloto, compare páginas/marcadores/trechos com a versão atual e só avance com equivalência demonstrada.
- O `INDEX.md` registra qual versão é a oficial de cada obra durante a transição; citações antigas (arquivo/página) precisam continuar resolvendo ou ganhar mapa de correspondência.
- Versão antiga só sai de cena por decisão do dono, após verificação completa da nova e backup de ambas.

## Checklist de aceite da migração

- [ ] Manifesto de hashes da origem gerado antes da cópia
- [ ] Destino com mesma contagem de arquivos e mesmos hashes
- [ ] `INDEX.md` íntegro e coerente com o destino
- [ ] Índice FTS5 reconstruído no destino; buscas de controle aprovadas
- [ ] Tools de conhecimento testadas no destino
- [ ] Origem preservada como backup; destino declarado oficial pelo dono
- [ ] Backup do novo local oficial atualizado (`backup_restore.md`)

## O que nunca fazer

- Mover (em vez de copiar) o único exemplar do acervo.
- "Limpar" duplicados, renomear ou reorganizar durante a migração — migração e reorganização são operações separadas, e reorganização exige ordem expressa.
- Confiar em sincronização em nuvem como prova de integridade sem conferência de hashes.
- Apagar a origem porque "a cópia parece igual".
