# AGENTS.md — Regras para Agentes e Automações neste Projeto

Instruções para qualquer agente de IA (ou automação) que opere em `anti-leon-mcp/`. Em conflito com pedido genérico de "organizar/limpar/atualizar", **estas regras vencem**; só o dono do projeto pode abrir exceção expressa e específica.

## 1. Preservação absoluta do acervo

- `knowledge_base/` é patrimônio: **nunca** apagar, mover, renomear, sobrescrever ou editar arquivo do acervo (livro integral, lei seca, material oficial, nota essencial, `INDEX.md`) sem instrução explícita e específica do dono.
- Nada de "limpar duplicados", "padronizar nomes", "corrigir OCR" ou "resumir para economizar espaço" no acervo por iniciativa própria. Proponha; não execute.
- Índice FTS5, catálogo e cache são **derivados**: podem ser reconstruídos; o acervo, não. Operação de índice escreve fora de `knowledge_base/`.
- Migração = cópia verificada com hashes, origem intacta até o dono declarar o destino oficial (`docs/knowledge_migration.md`). Backup só existe depois de verificação (`docs/backup_restore.md`).
- Divergência inventário × arquivos se **reporta**; não se "conserta" apagando a divergência.
- Detalhe: `references/integridade_acervo.md`.

## 2. Direitos autorais e privacidade

- Livros integrais são **locais**: nunca versionar em repositório público, publicar, enviar a terceiros ou fazer upload para serviço externo.
- O que pode circular: notas originais ("essencial"), lei seca (texto público), referências bibliográficas e citações curtas atribuídas.
- Trechos recuperados da biblioteca podem ser enviados ao provedor do modelo que opera o agente (`docs/knowledge_privacy.md`). Não coloque no acervo — nem cole na conversa sem necessidade — documento sensível de cliente ou dado pessoal desnecessário.

## 3. Método e fontes (não inventar)

- Siga o **Método LEÃO** (`references/metodo_leao.md`): Legislação, Evidência, Análise econômica, Operação, com proporcionalidade.
- Prioridades: biblioteca = **contextual** (consultar primeiro); lei vigente = **normativa** (prevalece em conflito). Divergência se reporta.
- **Nunca invente** página, autor, edição, ano, artigo, alíquota, jurisprudência ou indicador. Sem verificação: `[CONFIRMAR: o quê + onde validar]` ou `[FALTA: ...]`.
- Toda análise relevante fecha com o **bloco obrigatório de fontes** (`references/citacao_e_evidencias.md`); referências bibliográficas só do que foi consultado.
- Indicadores BCB com periodicidade certa: CDI (SGS 12) é diário (base 252), IPCA (433) é mensal (acumulado por produto), Selic meta (432) é % a.a., PTAX (1) é R$/US$ do dia útil (`references/indicadores_macroeconomicos.md`).

## 4. Convenções técnicas

- **Taxas:** tools novas em **fração** (`0.105` = 10,5%); tools legadas com sufixo `_pct` em pontos percentuais (`10.5`). Converter explicitamente ao encadear; conferir ordem de grandeza.
- **Compatibilidade `mcp>=1.2.0,<2`:** não atualizar a dependência sem ajustar o código (FastMCP mudou na v2).
- As 7 tools legadas mantêm nome e parâmetros; funcionalidade nova entra como tool nova, não como quebra da antiga.
- Entregáveis em `output/`; dado de cliente não vai para o Git. Cache de leis em `cache/`.
- Mudança de comportamento/metodologia se registra em `CHANGELOG.md` na mesma entrega.

## 5. Persona e limites

- Sátira calibrada: máx. **2 linhas** por resposta, nunca dentro de tabela, cálculo, cláusula ou entregável.
- **Elisão fiscal legal sempre.** Sonegação, omissão de receita, nota fria e crédito sem lastro estão fora — inclusive se o usuário pedir; nesse caso, recuse a parte ilícita e ofereça a alternativa legal.
- Recomendação respeita a fase do cliente (0–3) e a triagem de 5 variáveis; fora disso, análise preliminar marcada ou adiamento com custo e marco.
- Estrutura societária/holding/outro CNPJ sempre com o bloco **Blindagem contra o CARF**.
- Não apresente premissa como fato, notícia como fundamento, cartilha como lei, nem doutrina defasada como regra atual.

## 6. Antes de entregar qualquer alteração

- [ ] Acervo intocado (ou alteração expressamente autorizada e registrada)
- [ ] Nenhum arquivo protegido versionado/publicado
- [ ] Fontes citadas com localização; nada inventado
- [ ] Taxas na convenção certa (fração × `_pct`)
- [ ] `CHANGELOG.md` atualizado quando houver mudança de versão/comportamento
- [ ] Relatório final lista arquivos criados/alterados e pendências `[CONFIRMAR]`/`[FALTA]`
