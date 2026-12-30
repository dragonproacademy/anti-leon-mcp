# Changelog — ANTI LEON

Formato inspirado em [Keep a Changelog](https://keepachangelog.com/pt-BR/); versões do projeto (metodologia + servidor). Datas em AAAA-MM-DD.

## [Não lançado] — correções Must fix + Should fix + Nice to have da auditoria ponytail-audit

### Corrigido
- **Biblioteca privada fora do Git por padrão:** `.gitignore` ignora `knowledge_base/*` e libera só `.gitkeep`, `INDEX.md`, `essencial-*.md` e `lei-*.md`; livro integral local não entra num `git add .` (arquivo já versionado continua versionado).
- **Teto de horizonte:** prazo em meses limitado a 1200 e em anos a 100 nas engines que alocam por período (econômico, patrimônio, consórcio, holding, fluxo de caixa, valuation); acima disso, erro claro em vez de matar o processo por memória.
- **NaN/infinito recusados** na entrada das engines de economia, capital de giro, radar de vazamentos, patrimônio, holding, fluxo de caixa, cenários e comparador de regimes (validação finita única em `financial_math`).
- **Crédito/custo fixo negativos** no comparador de regimes são recusados (invertiam a conta em silêncio).
- **Payback conta mês de prejuízo:** fluxo negativo entra no acumulado; investimento 100 com fluxos [-50, 150] recupera em 2,0 períodos.
- **Entregável confinado:** Word/Excel (e fallback do dashboard) resolvem o caminho final e recusam symlink que aponta pra fora de `output/`.
- Testes de regressão dos 6 achados em `tests/test_must_fix_ponytail.py`.
- **Extrator com teto:** arquivo acima de 50 MB e DOCX/XLSX com conteúdo descompactado acima de 200 MB (zip bomb) viram status `erro` claro sem extrair; XLSX lê valores em fluxo linha a linha, sem guardar a aba inteira.
- **OCR com teto:** no máximo 50 páginas por chamada, prazo de 60 s por página, uma página renderizada por vez nos dois caminhos (PyMuPDF e pdf2image); retorno avisa `paginas_processadas`/`paginas_total` e o que ficou fora.
- **Busca ordena antes de cortar:** consulta FTS5 usa `ORDER BY bm25` antes do `LIMIT`; melhor trecho não fica fora do corte de candidatos.
- **Cruzar doutrina×lei:** cache fora do prazo de 7 dias entra com aviso **CACHE VENCIDO** em destaque e a busca legal é por termos, não pela frase inteira do assunto.
- **Filtro por autor dentro da busca:** `search_library(autor=...)` filtra no SQL (sem acentos) antes do corte; `pesquisar_doutrina` não corta mais antes de filtrar.
- **Índice confere hash:** arquivo até 16 MB com tamanho+data iguais tem o SHA-256 conferido na indexação incremental; troca com data preservada é reextraída.
- **Busca sem escrita à toa:** índice pronto e base inalterada devolvem estatísticas sem escrever; SQLite em WAL com `busy_timeout` de 30 s, leitura não trava com escritor ativo.
- Testes de regressão dos achados 7-13 em `tests/test_should_fix_ponytail.py`.
- **Validação de número única:** valuation, leilão, consórcio e operações usam `financial_math.validar_numero_finito` (cópias locais removidas); comportamento válido igual.
- **Texto seguro de Excel único:** `engines.dashboard.texto_seguro_excel`, importado pelo `server.py` (cópia removida).
- **Capa duplicada removida:** `assets/anti-leon-capa.png` (mesmo hash da raiz, referenciada pelo README) apagada, -1,9 MB.
- **CI travado e tipado:** ruff/mypy/bandit/pytest em versão exata igual ao `requirements.lock`; mypy roda `server.py engines knowledge` sem `ignore_errors` (8 erros corrigidos: anotações em OCR/indexer e `type: ignore` mortos removidos).
- **Dependência em fonte única:** lista mora só no `requirements.txt`; `pyproject.toml` lê via `dynamic` do setuptools.

## [3.2.0] — 2026-12-21 (correções da auditoria)

### Corrigido
- **Validação e erros estruturados:** entrada inválida recusada com mensagem clara — negativo, `NaN`/`inf` e alíquota `_pct` fora de 0–100 em `simular_reforma_tributaria`/`gerar_planilha_simulador_excel` levantam `ValueError` (MCP-001); demais tools retornam erro estruturado `{"sucesso": False, "tool": ..., "erro": ...}` em vez de exceção crua ou texto ambíguo (MCP-006). Resultado vazio continua não sendo erro.
- **Limites normalizados:** parâmetro `limite` limitado a [1, 50] nas tools de busca/radar (MCP-007); `indexar_biblioteca_privada` repassa `limite_documentos` (MCP-002); tetos de payload HTTP/RSS/BCB e escrita atômica de cache (MCP-005, SEC-002).
- **BCB:** número do SGS aceita vírgula decimal/milhar pt-BR e IPCA só acumula 12 meses **consecutivos** (MCP-003); séries consultadas em paralelo (PERF-002).
- **Legislação:** cache com TTL de 7 dias usado sem rede; vencido rebusca e só vira fallback se a rede falhar (PERF-002).
- **Entregáveis e confinamento:** Word com teto de 200.000 caracteres, nome sem extensão dupla e stem limitado; nome de empresa no Excel sanitizado (nunca vira fórmula); OCR restrito a `knowledge_base/` (SEC-003).
- **Conhecimento:** `\n` literal removido das tools de conhecimento — quebra de linha é quebra de verdade (SYN-001); consultas ao índice só com placeholders parametrizados (SEC-004); PDF protegido tenta só senha vazia (SEC-005).
- **Performance:** índice reutiliza documento inalterado sem re-hash (PERF-001), pré-filtro FTS5 na busca semântica (PERF-003), imports/pastas preguiçosos — nada é criado no import (PERF-004), schema FTS5 external-content (PERF-006).
- **Versão do servidor** exposta como 3.2.0 (MCP-004), consistente em README/SKILL/CHANGELOG (DOC-001).

### Testes e documentação
- **TEST-001:** fixtures binárias (PDF com/sem texto e inválido, DOCX com título/tabela, XLSX multi-aba com fórmula) geradas em runtime em diretório temporário (`tests/sinteticas.py`, `tests/conftest.py`); binários removidos das fixtures — clone limpo, sem binário no repositório, passa na suíte.
- **TEST-002:** `test_semantico_real` isolado da `knowledge_base/` real (biblioteca sintética em tmp) e novo `tests/test_server_tools.py` com mocks httpx de Planalto/Reuters/BCB (cache TTL, limite do radar, IPCA não consecutivo e com vírgula, gather do BCB) e regressões de simulação inválida, `\n` literal (SYN-001), Word (extensão/teto), OCR confinado e fórmula sanitizada no Excel.
- **SYN-003:** lint dos testes corrigido (F401/E401/E741/SIM401/C408).
- **CI-001:** workflow `.github/workflows/ci.yml` (clone limpo, Python 3.12/3.13, `permissions: contents: read`) com ruff/mypy/bandit no código de produção e `pytest -q`.
- **DOC-001:** README/SKILL documentam os 9 formatos suportados, a decisão do dono de versionar só essenciais + lei seca pública (integrais locais), erros estruturados, CI em clone limpo e limitações (`float` sem `Decimal`, OCR opcional, semântico TF-IDF lexical).

### Mantido
- 34 tools com assinaturas e convenção `_pct` legado; `mcp>=1.2.0,<2`; acervo `knowledge_base/` intocado.

## [3.1] — 2026-12-21 (Etapa 5)

### Adicionado
- **16 tools novas (total 34):** `comparar_regimes_tributarios`, `simular_holding`, `analisar_leilao`, `analisar_consorcio`, `valuation_empresa`, `radar_vazamento_dinheiro`, `simular_cenario`, `capital_de_giro`, `projecao_patrimonio`, `comparar_pf_pj`, `custo_folha_real`, `precificacao_margem`, `gerar_dashboard_caixa`, `pesquisar_semantico`, `status_ocr_local`, `extrair_texto_ocr`. Taxas em fração; premissas em cada retorno; projeção nunca é garantia.
- **Engines novos:** `valuation_engine` (múltiplos + DCF/Gordon), `auction_engine` (deságio/margem/yield/lance máximo), `consortium_engine` (CET via TIR), `operations_engine` (folha real, precificação, PF×PJ), `dashboard` (HTML autocontido sem CDN + Excel, em `output/`).
- **Busca semântica local opcional:** TF-IDF/cosseno só com stdlib sobre o índice FTS5 (`knowledge/semantic.py`) — similaridade lexical ponderada, **não** embedding neural.
- **OCR opcional local:** detecção de tesseract/pytesseract/renderização com instrução de instalação quando ausente (`knowledge/ocr.py`); nada é instalado automaticamente e PDF sem texto continua reportando a necessidade de OCR.
- Testes da Etapa 5 (engines, knowledge, dashboard, tools) com fixtures sintéticas.

### Mantido
- 18 tools anteriores com assinaturas e convenção `_pct` legado; `mcp>=1.2.0,<2`; acervo `knowledge_base/` intocado (inventário SHA-256 antes/depois).

## [3.0] — 2026-12-21

### Adicionado
- **Método LEÃO** como metodologia oficial: **L**egislação, **E**vidência, **A**nálise econômica, **O**peração, com proporcionalidade (consulta rápida × análise padrão × decisão estrutural) — `references/metodo_leao.md`.
- **Protocolo de prioridade** explícito: biblioteca privada = prioridade **contextual** (primeira a consultar); lei vigente = prioridade **normativa** (prevalece em conflito).
- **Bloco obrigatório de fontes** ao final de toda análise relevante, com regras de citação e proibição de inventar página, autor, edição ou jurisprudência — `references/citacao_e_evidencias.md`.
- **Biblioteca privada documentada e operável:** catálogo, indexação FTS5, pesquisa doutrinária ranqueada, localização de referência jurídica, cruzamento doutrina × legislação, verificação de integridade e referências bibliográficas do que foi efetivamente consultado — `references/biblioteca_privada.md`, `references/pesquisa_doutrinaria.md`, `references/integridade_acervo.md`, `docs/knowledge_*.md`.
- **Preservação absoluta do acervo:** regras de inventário, hashes, backup verificado, migração por cópia verificada e restauração em pasta separada — `docs/knowledge_migration.md`, `docs/backup_restore.md`, `AGENTS.md`.
- **Engenharia econômica** como letra A do método: economia anual líquida, payback simples/descontado, ROI com horizonte, VPL com sensibilidade, custo da inércia, faturamento equivalente e placar do caixa, com Guia do Engenheiro Econômico — `references/engenharia_economica.md`, `references/economia_anual.md`.
- **Indicadores macroeconômicos sem erro de periodicidade:** SGS 432 (Selic meta, % a.a.), 12 (CDI, % ao dia, anualização base 252), 433 (IPCA mensal, acumulado por produto dos fatores) e 1 (PTAX venda) — `references/indicadores_macroeconomicos.md`.
- **Tools novas de conhecimento:** `catalogar_biblioteca_privada`, `indexar_biblioteca_privada`, `pesquisar_doutrina`, `localizar_referencia_juridica`, `cruzar_doutrina_legislacao`, `verificar_integridade_biblioteca`, `gerar_referencias_bibliograficas`.
- **Tools novas econômicas:** `calcular_economia_anual`, `analisar_investimento`, `custo_da_inercia`, `placar_do_caixa`.
- Seção **Engenharia Econômica Aplicada** acrescentada aos references de reforma, holdings/sucessão, leilões/consórcios, motor de estágios, auditoria de contador/BPO, Dia do CFO e Operação Custo Zero.
- Documentação em `docs/` (base de conhecimento, migração, privacidade, indexação, backup/restauração) e regras para agentes futuros em `AGENTS.md`.

### Alterado
- `SKILL.md` e `README.md` atualizados para a 3.0 preservando identidade, persona, instalação, registro Antigravity/Claude Code e as 7 tools legadas.
- **Convenção de taxas:** tools novas recebem/devolvem taxas em **fração** (`0.105` = 10,5%); tools legadas mantêm parâmetros `_pct` em pontos percentuais (`10.5`) por compatibilidade. Conversão explícita na fronteira entre tools.
- Correções de precisão na documentação: defaults de alíquota das tools legadas são **premissas de cenário**, não alíquota oficial; CDI é taxa diária e IPCA da série 433 é mensal (acumulado se calcula); contador/BPO são auditados e decididos com o usuário, sem generalização sobre a classe.

### Mantido (compatibilidade)
- As **7 tools legadas** com os mesmos nomes e parâmetros: `consultar_legislacao_oficial`, `radar_noticias_reuters`, `simular_reforma_tributaria`, `gerar_planilha_simulador_excel`, `consultar_biblioteca_privada`, `gerar_documento_word`, `consultar_indicadores_bcb`, além do prompt `anti_leon_persona`.
- Persona e sátira calibrada (máx. 2 linhas, nunca em tabela/cálculo/cláusula/entregável); elisão fiscal legal sempre.
- Módulo CFO Pessoal / Family Office Digital (estágios 0–3, Dia do CFO, auditoria, delegação pronta) e Operação Custo Zero.
- Compatibilidade **`mcp>=1.2.0,<2`**: na v2 o FastMCP mudou de nome e o import quebra; não atualizar sem ajustar o código.
- Acervo `knowledge_base/` intocado pela atualização de documentação/metodologia; livros integrais seguem locais por direitos autorais.

## [2.x] — 2026-12-21 (anterior)

### Adicionado
- Módulo CFO Pessoal / Family Office Digital: motor de estágios (Fases 0–3), onboarding Raio-X + Plano de 90 Dias, Dia do CFO mensal, auditoria de contador/BPO, delegação pronta.
- Operação Custo Zero: fronteira legal sozinho × profissional, stack gratuita gov.br/celular, Pasta Única.
- Biblioteca privada expandida (livros integrais convertidos, materiais oficiais da reforma, lei seca) com notas "essencial" originais e cache de leis semeado.
- References modulares de reforma IBS/CBS, holdings/sucessão, leilões/consórcios e entregáveis Excel/Word; triagem de 5 variáveis, Blindagem contra o CARF e Modo Raio-X de documentos na skill.

## [1.x] — 2026-12-21 (inicial)

### Adicionado
- Servidor MCP local (FastMCP) com 7 tools: legislação oficial (Planalto + cache), radar de notícias, simulador da reforma, planilha Excel dinâmica, biblioteca privada, documento Word e indicadores BCB; prompt de persona ANTI LEON.
