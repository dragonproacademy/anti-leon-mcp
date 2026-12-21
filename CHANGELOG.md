# Changelog — ANTI LEON

Formato inspirado em [Keep a Changelog](https://keepachangelog.com/pt-BR/); versões do projeto (metodologia + servidor). Datas em AAAA-MM-DD.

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
