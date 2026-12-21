# Integridade do Acervo — Preservação Absoluta

> O acervo (`knowledge_base/`) é patrimônio de trabalho: livros integrais convertidos, lei seca, materiais oficiais e notas originais. Reconstruir custa tempo e, em alguns casos, é impossível (originais podem não estar mais à mão). A regra é preservação absoluta: **o acervo se lê, se cataloga, se indexa e se copia para backup — não se edita, não se "limpa", não se reorganiza sem ordem expressa do dono.**

## Regras invioláveis

1. **Nunca apagar, mover, renomear ou sobrescrever** arquivo do acervo sem instrução explícita e específica do dono, registrada.
2. **Nunca editar o conteúdo** de livro integral, lei seca ou material oficial — nem para "corrigir OCR", nem para resumir, nem para formatar. Correção de leitura se faz em nota separada.
3. **Índice e catálogo são derivados.** `indexar_biblioteca_privada` (FTS5) e `catalogar_biblioteca_privada` leem o acervo e escrevem fora dele (índice/cache). Se o índice corromper, apaga-se o índice e reconstrói — o acervo não é tocado.
4. **Notas novas são arquivos novos** (ex.: novo `essencial-*.md`), nunca inserções dentro da obra integral.
5. **Migração é cópia verificada, nunca mudança no escuro** (ver `docs/knowledge_migration.md`): origem intacta até a cópia passar na verificação de integridade e o dono autorizar o destino como oficial.
6. **Backup antes de qualquer operação em lote** que toque a pasta, mesmo as aparentemente inofensivas (ver `docs/backup_restore.md`).

## Inventário

O inventário de referência combina:

- `knowledge_base/INDEX.md` — inventário humano (obra, autor, arquivo, páginas, tamanho, páginas sem texto).
- Catálogo gerado por `catalogar_biblioteca_privada` — inventário de máquina no momento da consulta.
- Manifesto de hashes (SHA-256) quando gerado — prova de conteúdo idêntico entre cópias/momentos.

Divergência entre inventário e pasta (arquivo faltante, arquivo novo não catalogado, tamanho diferente) é **achado a reportar**, não problema a "consertar" apagando a divergência. Primeiro reporta, depois o dono decide.

## Verificação de integridade

`verificar_integridade_biblioteca` deve responder, sem modificar nada:

| Checagem | O que detecta |
|---|---|
| Arquivos do inventário × arquivos presentes | Apagamento acidental, cópia incompleta |
| Tamanho (bytes) por arquivo | Truncamento, sobrescrita parcial |
| Hash SHA-256 (quando houver manifesto) | Alteração de conteúdo mesmo com mesmo tamanho |
| Marcadores de página presentes nos `.md` convertidos | Conversão refeita/quebrada, edição indevida |
| Arquivos presentes e não catalogados | Material novo ainda não inventariado (catalogar, não apagar) |

Rode a verificação: após qualquer migração/backup/restauração, após operação em lote na pasta, e periodicamente na revisão trimestral do Dia do CFO.

## Backup (resumo; detalhe em `docs/backup_restore.md`)

- **O que:** pasta `knowledge_base/` inteira + `INDEX.md` + manifesto de hashes + notas originais. Cache de leis e índice FTS5 são reconstruíveis (backup opcional).
- **Onde:** pelo menos uma cópia fora da máquina de trabalho (disco externo/nuvem privada do dono). Livro integral protegido não vai para repositório público nem serviço de terceiros sem decisão consciente do dono.
- **Quando:** após entrada de material novo, antes de migração, e em rotina (ex.: mensal, junto ao Dia do CFO).
- **Prova:** backup só existe depois de verificação (contagem de arquivos + hashes conferidos na cópia). Cópia não verificada é esperança, não backup.

## Se algo der errado

1. **Pare** qualquer operação em lote em andamento.
2. **Não tente "arrumar"** apagando/restaurando por cima sem diagnóstico: restauração por cima destrói a evidência do que faltava.
3. Reporte: o que divergiu (arquivo, tamanho/hash esperado × encontrado), quando foi notado, qual backup íntegro mais recente existe.
4. Restaure a partir do backup verificado para uma **pasta separada**, compare, e só então — com autorização do dono — promova a cópia restaurada.

## Para agentes futuros

Estas regras valem também para qualquer agente/automação que opere no projeto (ver `AGENTS.md` na raiz). Em caso de conflito entre "deixar a pasta organizada" e preservar, **preservar vence**. Organização nova se propõe ao dono; não se executa no acervo por iniciativa própria.
