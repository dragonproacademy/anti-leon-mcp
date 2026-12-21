![ANTI LEON — MCP AI TAX](anti-leon-capa.png)

# 🦁 ANTI LEON — Inteligência Tributária, Blindagem Patrimonial e Engenharia Financeira

> **O leão ruge. A gente calcula, planeja e passa por cima — dentro da lei.**

O **ANTI LEON** é um servidor **MCP (Model Context Protocol)** local que transforma seu agente de IA (Antigravity, Claude Code ou qualquer cliente MCP) num estrategista tributário sênior: reforma tributária, elisão fiscal legal, holdings, blindagem patrimonial, simulação de IBS/CBS e Split Payment, radar de notícias fiscais e planilhas de impacto prontas para decisão.

Enquanto o governo inventa imposto novo com nome bonito e a oposição faz live indignada, o ANTI LEON faz o que importa: **número, lei e fluxo de caixa**. Sem sonegação, sem achismo e sem recomendação sem fonte: contador, BPO e advogado entram como terceiros auditados e gerenciados — execução delegada, auditoria e decisão com você.

**Versão 3.2.0** — Método LEÃO, biblioteca privada indexada (FTS5), engenharia econômica expandida (34 tools: regimes, holding, leilão, consórcio, valuation, cenários, capital de giro, patrimônio, PF×PJ, folha, precificação, dashboard), busca semântica local TF-IDF e OCR opcional. A 3.2.0 é a release de correções da auditoria sobre a Etapa 5 (3.1): validação de entrada, erros estruturados, cache de legislação com TTL, confinamento do OCR e suíte de testes que roda em clone limpo, sem binários de fixture (detalhe no `CHANGELOG.md`). Histórico em [`CHANGELOG.md`](CHANGELOG.md); regras para agentes em [`AGENTS.md`](AGENTS.md).

---

## 🦁 Método LEÃO

Toda análise relevante passa por quatro letras, com profundidade proporcional ao risco e ao valor em jogo:

| Letra | Nome | Pergunta |
|---|---|---|
| **L** | Legislação | O que a norma vigente permite, exige ou veda? (dispositivo + vigência conferidos) |
| **E** | Evidência | O que a doutrina da biblioteca privada, a jurisprudência verificada e os documentos do caso sustentam? |
| **A** | Análise econômica | Quanto economiza por ano, em quanto tempo paga, qual o VPL e quanto custa não decidir? |
| **O** | Operação | Quem faz, com que documento, em que prazo, e como auditar? |

**Protocolo de prioridade (não confundir):** a biblioteca privada tem prioridade **contextual** — é a primeira a consultar, para conceito e controvérsia. A lei vigente tem prioridade **normativa** — em conflito, ela prevalece sobre doutrina, cartilha e notícia. Divergência entre fontes é reportada, nunca escondida. Detalhe em `references/metodo_leao.md`.

## ⚔️ O que ele faz

| Funcionalidade | O que entrega |
|---|---|
| **Método LEÃO** | Legislação + Evidência + Análise econômica + Operação, com proporcionalidade e bloco obrigatório de fontes |
| **Consulta à legislação oficial** | Busca trechos direto no texto do Planalto: LC 214/2025, LC 227/2026 e CTN (Lei 5.172/1966) |
| **Radar de notícias fiscais** | Monitora Reuters, Valor Econômico e InfoMoney via Google News RSS (contexto, não fundamento) |
| **Simulador da Reforma Tributária** | Impacto do IVA Dual (IBS + CBS), créditos B2B, Split Payment e diferença mensal/anual no caixa |
| **Planilha Excel dinâmica** | `.xlsx` com fórmulas vivas: mudou a premissa, o impacto recalcula sozinho |
| **Biblioteca privada (RAG local)** | Busca nos livros/documentos de `knowledge_base/` (9 extensões: `.md`, `.markdown`, `.txt`, `.pdf`, `.docx`, `.xlsx`, `.xlsm`, `.csv`, `.tsv`) e devolve o trecho com arquivo e página/seção |
| **Biblioteca indexada (FTS5)** | Catálogo, índice de busca reconstruível, pesquisa doutrinária ranqueada, cruzamento doutrina × legislação e verificação de integridade do acervo |
| **Engenharia econômica** | Economia anual líquida, payback, ROI, VPL, custo da inércia, faturamento equivalente e placar do caixa |
| **Documento Word** | `.docx` formatado (parecer, minuta, notificação) gerado em `output/` |
| **Indicadores BCB ao vivo** | Selic meta, CDI, IPCA e Dólar PTAX direto da API do Banco Central, com periodicidade correta (ver abaixo) |
| **Cache de leis** | Cópia local das leis do Planalto em `cache/` — se o portal cair, a consulta responde do cache com data |
| **Skill multi-referência** | Guias modulares em `references/` carregados só quando o tema pede |
| **CFO Pessoal / Family Office Digital** | Torre de controle para quem começa do zero: motor de estágios Fases 0–3, onboarding Raio-X + Plano de 90 Dias, Dia do CFO mensal, auditoria de contador/BPO e mensagens prontas de delegação |
| **Operação Custo Zero** | Caixa curto sem escritório caro: fronteira legal sozinho × profissional (MEI dispensado de contador, ME/EPP com carimbo obrigatório), stack gratuita gov.br/celular e Pasta Única de 15 min/mês que derruba honorário |
| **Persona ANTI LEON** | Prompt pronto com postura capitalista, pró-mercado e foco 100% em elisão fiscal legal |
| **Base de conhecimento local** | Seus livros, PDFs e documentos em `knowledge_base/` têm prioridade contextual nas respostas; a lei vigente decide em caso de conflito |

## 📐 Engenharia econômica

Estratégia sem número é opinião com artigo citado. As tools econômicas respondem, com premissas declaradas:

- **Economia anual líquida** — caixa que sobra por ano, já descontados os custos recorrentes da estrutura (`references/economia_anual.md`).
- **Payback** simples e descontado, **ROI** com horizonte declarado e **VPL** com taxa de desconto e sensibilidade.
- **Custo da inércia** — quanto a espera custa por mês/ano numa decisão já validada.
- **Faturamento equivalente** — quanto você precisaria vender a mais, na sua margem, para gerar o mesmo caixa da economia.
- **Placar do caixa** — painel mensal curto: carga efetiva, economia capturada, inércia acumulada, colchão do split, próxima decisão com dono e prazo.

Guia completo em `references/engenharia_economica.md`.

## 📚 Biblioteca privada, FTS5 e privacidade

- O acervo (`knowledge_base/`) reúne livros convertidos integralmente, materiais oficiais/práticos, lei seca e notas "essencial" originais, inventariados em `knowledge_base/INDEX.md`.
- **Preservação absoluta:** o acervo se lê, cataloga e indexa — não se edita, apaga ou reorganiza sem ordem expressa do dono. O índice **FTS5** é derivado e reconstruível; se ele corromper, reconstrói-se o índice, nunca se mexe no acervo (`references/integridade_acervo.md`, `docs/knowledge_indexing.md`).
- **Formatos suportados (9 extensões):** `.md`, `.markdown`, `.txt`, `.pdf`, `.docx`, `.xlsx`, `.xlsm`, `.csv`, `.tsv`. PDF sem texto é reportado como necessitando OCR (nunca inventa conteúdo); DOCX/XLSX/CSV/TSV citam seção/aba/célula ou linha/coluna quando não há página física — página nunca é inventada.
- **Direitos autorais e o que é versionado (decisão do dono):** o `knowledge_base/` **versionado** contém apenas as notas "essencial" originais e a lei seca (texto público) — decisão expressa do dono do projeto. Livros integrais ficam **somente na máquina local**; não são versionados em repositório público nem enviados a terceiros. Circulam notas originais, lei seca, referências e citações curtas atribuídas.
- **Privacidade — leia isto:** os arquivos moram localmente, mas os **trechos recuperados** numa consulta são devolvidos ao agente e podem ser enviados ao **provedor do modelo de linguagem** que o opera, sujeitos aos termos desse provedor/plano. Não coloque no acervo documento que não possa circular nesse fluxo sem decisão consciente. Detalhe em `docs/knowledge_privacy.md`.
- Migração e backup seguem cópia verificada com hashes: `docs/knowledge_migration.md` e `docs/backup_restore.md`.

## 🧰 Tools (ferramentas MCP)

### Convenção de taxas: fração × `_pct` legado

- **Tools novas** (econômicas/conhecimento): taxas em **fração** — `0.105` = 10,5%, `0.28` = 28%.
- **Tools legadas**: parâmetros com sufixo **`_pct`** em **pontos percentuais** — `10.5` = 10,5%, `28.0` = 28%.
- Ao encadear uma tool na outra, converta (`fração = pct / 100`) e confira a ordem de grandeza. Defaults de alíquota das tools legadas são **premissas de cenário**, não alíquota oficial: confirme ano, regime, ente e redução na lei vigente antes de precificar ou recomendar.

### Erros estruturados e limites normalizados

- **Sucesso** mantém os tipos legados: `str` (markdown) ou `dict`, conforme a tool; as assinaturas das 7 tools legadas não mudam.
- **Erro** é estruturado: `{"sucesso": False, "tool": "<nome>", "erro": "<mensagem>"}`. Exceção: a validação de entrada de `simular_reforma_tributaria` e `gerar_planilha_simulador_excel` levanta `ValueError` com mensagem clara (negativo, `NaN`/`inf` e alíquota `_pct` fora de 0–100 são recusados, não simulados).
- **Resultado vazio não é erro:** nenhum trecho/notícia localizado continua sendo `str` explicando a ausência — nada é inventado para preencher.
- **Limites são normalizados:** parâmetro `limite` de resultados é limitado ao intervalo [1, 50]; `gerar_documento_word` aceita no máximo 200.000 caracteres de conteúdo e nunca gera extensão dupla (`parecer.docx` continua `parecer.docx`); `extrair_texto_ocr` só aceita caminho dentro de `knowledge_base/`; nome de empresa no Excel é sanitizado e nunca vira fórmula na planilha.

### Tools legadas (7, mantidas)

#### `consultar_legislacao_oficial`
Consulta o texto oficial de leis tributárias no Portal do Planalto e retorna os trechos que contêm o termo buscado.

- `termo_busca` *(obrigatório)* — ex.: `"split payment"`, `"crédito presumido"`, `"alíquota zero"`
- `lei` — `LC_214_2025` (padrão) · `LC_227_2026` · `CTN_5172`

> Exemplo de pedido ao agente: *"Consulta na LC 214 o que ela diz sobre split payment."*

#### `radar_noticias_reuters`
Monitora notícias recentes de economia e tributação (Reuters, Valor, InfoMoney). Notícia é contexto e radar de mudança — nunca fundamento de alíquota ou regra.

- `tema` — padrão: `"reforma tributaria impostos economia Brasil"`
- `limite` — padrão: `6` notícias

> Exemplo: *"Roda o radar de notícias sobre IBS e CBS hoje."*

#### `simular_reforma_tributaria`
Simula o impacto do IVA Dual e do Split Payment no caixa da empresa. Retorna débito, crédito, imposto líquido, retenção estimada do split, diferença mensal/anual e variação percentual da carga.

- `faturamento_mensal` *(obrigatório)*
- `insumos_com_credito_mensal` *(obrigatório)* — compras de fornecedores que geram crédito
- `folha_pagamento_mensal` *(obrigatório)* — folha **não** gera crédito no IVA
- `aliquota_atual_efetiva_pct` — padrão: `11.33` (**premissa de cenário**: substitua pela carga efetiva apurada do caso)
- `aliquota_iva_dual_pct` — padrão: `28.0` (**premissa de cenário** de IVA cheio; para 2027, cenário de CBS de referência em torno de `10.5` — confirme a alíquota publicada para o ano/ente)
- `reducao_setorial_pct` — padrão: `0.0` (reduções da LC 214/2025, conforme o setor)

> Exemplo: *"Simula a reforma pra faturamento de 100 mil, insumos de 40 mil e folha de 25 mil."*

#### `gerar_planilha_simulador_excel`
Gera uma planilha `.xlsx` formatada, com fórmulas dinâmicas de comparativo de impacto, em `output/`.

- `nome_empresa` *(obrigatório)*
- `faturamento_mensal`, `insumos_mensal`, `folha_mensal` *(obrigatórios)*
- `aliquota_atual_pct` — padrão: `11.33` (premissa de cenário)
- `aliquota_iva_pct` — padrão: `28.0` (premissa de cenário)

> Exemplo: *"Gera a planilha do simulador pra minha empresa com esses números."*

#### `consultar_biblioteca_privada`
Busca um termo nos arquivos de `knowledge_base/` (9 extensões: `.md`, `.markdown`, `.txt`, `.pdf`, `.docx`, `.xlsx`, `.xlsm`, `.csv`, `.tsv`) e retorna os trechos com nome do arquivo e página (marcador `<!-- página N -->` nos `.md` convertidos) ou seção/aba/célula. Se nada for encontrado, diz — nunca inventa trecho.

- `termo` *(obrigatório)* — ex.: `"propósito negocial"`, `"desconsideração"`
- `limite` — padrão: `5` trechos

> Exemplo: *"Consulta na biblioteca o que os livros dizem sobre propósito negocial."*

#### `gerar_documento_word`
Gera um `.docx` formatado em `output/` a partir de markdown simples (`#`/`##`/`###` headings, `-` listas, `1.` listas numeradas, parágrafos). Ideal para pareceres, minutas de holding e notificações.

- `titulo` *(obrigatório)*
- `conteudo_markdown_simples` *(obrigatório)*
- `nome_arquivo` *(obrigatório)* — ex.: `"parecer-holding-familiar"`

> Exemplo: *"Gera o parecer em Word com esse conteúdo."*

#### `consultar_indicadores_bcb`
Consulta a API aberta do Banco Central (`api.bcb.gov.br`, séries SGS), com data de referência e fonte. Se a rede bloquear alguma série, informa o erro sem inventar valor. **Periodicidades — não confunda:**

| Indicador | Série SGS | Unidade | Leitura correta |
|---|---|---|---|
| Selic meta | 432 | % ao ano | Meta vigente definida pelo Copom |
| CDI | 12 | % **ao dia** | Anualizar capitalizando em 252 dias úteis: `(1 + cdi_diario)^252 − 1` |
| IPCA | 433 | % **no mês** | Acumulado é produto dos fatores: `Π(1 + ipca_mes) − 1` (12m = últimos 12 meses) |
| Dólar PTAX venda | 1 | R$/US$ | Cotação do dia útil; em fim de semana/feriado vale a última |

Detalhe e conversões em `references/indicadores_macroeconomicos.md`.

> Exemplo: *"Puxa Selic, CDI e IPCA do BCB antes de calcular o consórcio."*

### Tools novas de conhecimento (biblioteca)

| Tool | O que faz |
|---|---|
| `catalogar_biblioteca_privada` | Inventário do acervo: arquivos, categorias, tamanhos, páginas/marcadores |
| `indexar_biblioteca_privada` | (Re)constrói o índice FTS5 derivado a partir dos arquivos; nunca edita o acervo |
| `pesquisar_doutrina` | Busca doutrinária ranqueada, com trecho + arquivo + página/seção |
| `localizar_referencia_juridica` | Localiza dispositivo (artigo/parágrafo) na lei seca/biblioteca para validar citação |
| `cruzar_doutrina_legislacao` | Confronta a afirmação doutrinária com o texto legal vigente; divergência é reportada e a lei prevalece |
| `verificar_integridade_biblioteca` | Confere inventário × arquivos: faltantes, tamanhos, hashes, marcadores |
| `gerar_referencias_bibliograficas` | Monta as referências apenas das obras efetivamente consultadas |

### Tools novas econômicas (taxas em fração)

| Tool | O que faz |
|---|---|
| `calcular_economia_anual` | Economia anual líquida da decisão, já abatidos os custos recorrentes da estrutura |
| `analisar_investimento` | Payback (simples/descontado), ROI com horizonte e VPL com taxa declarada |
| `custo_da_inercia` | Custo de esperar numa decisão já validada, por período e capitalizado |
| `placar_do_caixa` | Painel mensal: carga efetiva, economia capturada, inércia, colchão do split, próxima decisão |
| `comparar_regimes_tributarios` | Regimes sobre o mesmo faturamento; folha sem crédito, split sem dupla dedução |
| `simular_holding` | Holding vs PF: locação e sucessão, alíquotas informadas (exige Blindagem CARF) |
| `analisar_leilao` | Deságio, custo total, margem, yield e lance máximo para margem alvo |
| `analisar_consorcio` | Custo total, CET simplificado via TIR e custo de oportunidade do lance |
| `valuation_empresa` | Múltiplos receita/EBITDA + DCF simplificado, faixa e equity value (não é laudo) |
| `radar_vazamento_dinheiro` | Vazamentos mensais anualizados e ranqueados pelo recuperável |
| `simular_cenario` | Base/otimista/pessimista com ranking por VPL |
| `capital_de_giro` | Ciclo financeiro, reserva e colchão do split payment |
| `projecao_patrimonio` | Patrimônio ano a ano com aportes e aporte necessário para meta |
| `comparar_pf_pj` / `custo_folha_real` / `precificacao_margem` | PF×PJ, custo real da folha e preço por markup divisor |
| `gerar_dashboard_caixa` | Dashboard HTML autocontido (sem CDN) ou Excel em `output/` |
| `pesquisar_semantico` | TF-IDF/cosseno local sobre o FTS5 — similaridade lexical, não embedding neural |
| `status_ocr_local` / `extrair_texto_ocr` | OCR opcional local; sem tesseract, reporta indisponível com instrução |

### Cache de leis
`consultar_legislacao_oficial` salva a cópia da lei em `cache/` na primeira consulta bem-sucedida. Cache dentro do **TTL de 7 dias** é usado sem rede; vencido, a tool rebusca no Planalto e, se a rede falhar, responde do cache vencido identificando a data do download. A pasta `cache/` está no `.gitignore`.

### Prompt `anti_leon_persona`
Carrega no agente a persona completa: estrategista tributário sênior, engenheiro financeiro, especialista em blindagem patrimonial, com sátira ácida calibrada sobre a voracidade fiscal (máx. 2 linhas, fora de tabelas/cálculos) e foco absoluto em **elisão fiscal legal** (LC 214/2025, LC 227/2026), proteção societária e fluxo de caixa.

---

## 🚀 Instalação

### Pré-requisitos
- Python 3.10+ (testado em 3.12)
- Um cliente MCP: Antigravity, Claude Code ou equivalente

### Passo a passo

```bash
# 1. Clone o repositório
git clone https://github.com/dragonproacademy/anti-leon-mcp.git
cd anti-leon-mcp

# 2. Crie o ambiente virtual
python3 -m venv .venv

# 3. Ative o ambiente
source .venv/bin/activate        # Linux/macOS
.venv\Scripts\activate           # Windows (PowerShell/CMD)

# 4. Instale as dependências
pip install -r requirements.txt

# 5. Teste a importação
python -c "import server; print('IMPORT_OK')"

# 6. Rode o servidor (stdio, padrão MCP)
python server.py
```

> ⚠️ **Atenção à versão do `mcp`:** o `requirements.txt` fixa `mcp>=1.2.0,<2`. Na v2 o FastMCP mudou de nome e o import quebra. Não “atualize” sem ajustar o código.

> 📚 **Biblioteca privada:** o repositório versiona, por decisão do dono, apenas notas "essencial" originais e lei seca pública em `knowledge_base/` — **não** contém os livros integrais (direitos autorais), que vivem só na máquina local. Para usar a pesquisa doutrinária completa, coloque seus arquivos em `knowledge_base/`, registre-os em `knowledge_base/INDEX.md`, rode `indexar_biblioteca_privada` e confira com `verificar_integridade_biblioteca`. Ver `docs/knowledge_base.md`.

### Registro no Antigravity
Adicione em `~/.gemini/config/mcp_config.json` (ajuste os caminhos absolutos):

```json
{
  "mcpServers": {
    "anti-leon": {
      "command": "/caminho/absoluto/anti-leon-mcp/.venv/bin/python",
      "args": ["/caminho/absoluto/anti-leon-mcp/server.py"]
    }
  }
}
```

No Windows, o Python do venv fica em `.venv\Scripts\python.exe`.

### Registro no Claude Code

```bash
claude mcp add anti-leon -- /caminho/absoluto/anti-leon-mcp/.venv/bin/python /caminho/absoluto/anti-leon-mcp/server.py
```

Depois, digite `/mcp` no chat (ou clique em **Refresh** no menu de MCP Servers do Antigravity) e confira se **`anti-leon`** aparece conectado.

## 🧪 Testes e verificação

- **Importação:** `python -c "import server; print('IMPORT_OK')"` deve imprimir `IMPORT_OK` (com o venv ativo).
- **Tools no cliente:** após registrar, confira no cliente MCP se `anti-leon` aparece conectado e lista as tools legadas e novas.
- **Acervo:** `catalogar_biblioteca_privada` e `verificar_integridade_biblioteca` devem fechar sem divergência; busca de controle com termo conhecido deve retornar trecho com arquivo/página.
- **Indicadores:** `consultar_indicadores_bcb` deve trazer série, valor e data; falha de rede deve ser reportada, nunca preenchida com valor inventado.
- **Cálculos:** confira a ordem de grandeza ao encadear tools (fração × `_pct`) e refaça um caso simples à mão (ex.: economia anual do exemplo em `references/economia_anual.md`).
- **Suíte automatizada:** com o venv ativo, `pip install pytest` e `.venv/bin/python -m pytest tests/ -q`. As fixtures binárias (PDF com/sem texto e inválido, DOCX, XLSX) são **geradas em runtime** em diretório temporário (`tests/sinteticas.py` + `tests/conftest.py`); nenhum teste depende de binário no repositório nem toca a `knowledge_base/` real — clone limpo passa. Planalto/Reuters/BCB são testados com mocks httpx, sem rede.
- **CI:** `.github/workflows/ci.yml` roda em clone limpo (Python 3.12/3.13, permissão só de leitura): `ruff`, `mypy` e `bandit` no código de produção (`server.py`, `knowledge/`, `engines/`) e a suíte `pytest -q` completa — sem acervo e sem rede externa. Se um teste precisar da biblioteca real ou de binário versionado, ele está errado e deve ser isolado com fixture sintética/mock.

---

## 💡 Dicas de uso

- **Alimente a base:** jogue livros, PDFs e documentos em `knowledge_base/` e registre no `INDEX.md` — a metodologia consulta a biblioteca primeiro (prioridade contextual) e valida na lei (prioridade normativa). Atenção à privacidade dos trechos (`docs/knowledge_privacy.md`).
- **2027 não é IVA cheio:** na transição, a CBS de referência fica em torno de 10,5% (10,4% com a redução) e o IBS em 0,1%, conforme o material oficial da Receita — confirme a alíquota publicada para o ano/ente antes de simular. Rode o cenário de 2027 e o de IVA cheio separadamente; ICMS/ISS continuam existindo na transição — não confunda com carga total.
- **Default não é alíquota oficial:** os padrões `11.33`/`28.0` das tools legadas são premissas de cenário. Substitua pela carga efetiva apurada e pela alíquota vigente do caso.
- **Crédito é arma:** a simulação mostra quanto vale comprar de fornecedor que gera crédito aproveitável. Use isso para renegociar fornecedor informal/Simples sem crédito — lembrando que crédito só vira economia se houver documento idôneo, recolhimento confirmado e saída para absorver.
- **Folha pesa:** mão de obra não gera crédito no IVA. Se o peso da folha no faturamento for alto, o impacto da reforma morde mais forte — o simulador expõe esse número.
- **Valide antes de afirmar:** peça ao agente para confirmar artigo e alíquota com `consultar_legislacao_oficial` e fechar com o bloco de fontes. Opinião sem lei é só barulho.
- **Planilha é entregável:** gere o `.xlsx`, ajuste as premissas nas células de entrada e apresente o comparativo. As fórmulas são vivas.
- **Saída organizada:** planilhas e documentos gerados caem em `output/` e estão no `.gitignore` — dado de cliente não vai para o Git.
- **Começando do zero?** Peça o onboarding Raio-X: 6 dados, classificação na Fase 0–3 e Plano de 90 Dias. O ANTI LEON bloqueia estrutura fora da sua fase (holding sem patrimônio é queimar caixa).
- **Dia do CFO:** 1× por mês, jogue extratos/DRE/guias e saia com o Painel de 5 Números, o placar do caixa, o valor exato do aporte e as mensagens prontas para contador/advogado/banco — delegação sem ficar cego.
- **Caixa curto? Operação Custo Zero:** MEI roda sem contador por lei; ME/EPP paga só o carimbo técnico em plano online básico. Stack oficial gratuita (App MEI, NFS-e nacional, e-CAC/DTE, assinatura gov.br, Registrato) + Pasta Única mensal de 15 minutos — organização você faz de graça, profissional só onde a lei exige.

## ⚠️ Limitações

- **Não substitui profissional habilitado:** contador e advogado tributarista validam o caso concreto, assinam onde a lei exige e respondem tecnicamente. O ANTI LEON prepara, calcula, audita e delega — não assina por ninguém.
- **Lei muda e regulamentação sai depois:** alíquotas, listas setoriais e regras de transição dependem de lei complementar, Comitê Gestor e regulamentação. Onde houver `[CONFIRMAR]`, valide no texto vigente antes de precificar, assinar ou emitir nota.
- **Simulação é cenário:** resultado depende das premissas (faturamento, insumos com crédito, folha, alíquotas). Premissa errada, conclusão errada — por isso o bloco de fontes e premissas é obrigatório.
- **Biblioteca tem data e ruído:** doutrina anterior à norma vigente descreve outro sistema; conversão/OCR pode esconder trecho. Busca não é leitura, e ausência de resultado não prova inexistência.
- **Rede pode falhar:** Planalto, Google News e API do BCB dependem de conectividade; cache de leis ajuda, mas indicador sem consulta não se inventa.
- **Privacidade do fluxo do agente:** trechos da biblioteca e documentos colados podem ir ao provedor do modelo (ver seção de privacidade).
- **Compatibilidade:** `mcp>=1.2.0,<2`; Python 3.10+ (testado em 3.12). Atualizar o `mcp` para a v2 sem ajustar o código quebra o servidor.
- **Precisão numérica (sem `Decimal`):** os cálculos usam `float` (IEEE 754) com arredondamento para centavos na apresentação — suficiente para cenário e decisão, **não** é apuração contábil/fiscal exata. Diferença de centavos contra o sistema do contador se resolve pelo sistema do contador; valor que vai para guia/declaração se confere na fonte.
- **OCR é opcional e local:** sem tesseract/pytesseract/renderização instalados pelo usuário, `extrair_texto_ocr` reporta indisponível com instrução de instalação — PDF escaneado sem texto continua sem texto pesquisável até o OCR rodar, e qualidade de OCR pode esconder/alterar trecho (confira o original antes de citar). O OCR só lê dentro de `knowledge_base/`.
- **Busca semântica é lexical, não neural:** `pesquisar_semantico` é TF-IDF/cosseno sobre o índice local — acha trecho tematicamente próximo por vocabulário compartilhado, mas não entende sinônimo distante nem substitui a busca exata/doutrinária; score alto é relevância lexical, não autoridade jurídica.

## 📖 Política de fontes

- Toda análise relevante fecha com **bloco obrigatório de fontes**: lei (dispositivo + vigência + onde conferido), doutrina efetivamente consultada (arquivo/página ou seção), dados (série BCB/data, documento do cliente ou "informado pelo usuário"), premissas e itens `[CONFIRMAR]`/`[FALTA]`.
- **Nunca inventar** página, autor, edição, artigo, alíquota ou jurisprudência. Sem verificação, marca-se `[CONFIRMAR]` com o caminho de validação.
- Notícia é radar/contexto; cartilha simplifica; doutrina interpreta; **lei vigente decide**. Referências bibliográficas listam só o que foi consultado.
- Regras completas em `references/citacao_e_evidencias.md`.

## 📁 Estrutura do projeto

```text
anti-leon-mcp/
├── server.py            # Servidor MCP (FastMCP): 7 tools legadas + tools novas + persona
├── SKILL.md             # Persona, Método LEÃO, triagem, Blindagem CARF, Raio-X, CFO/Family Office
├── README.md            # Este arquivo (3.2.0)
├── CHANGELOG.md         # Histórico de versões
├── AGENTS.md            # Regras de preservação/método para agentes futuros
├── references/          # Guias modulares da skill
│   ├── metodo_leao.md          # LEÃO, protocolo de prioridade, proporcionalidade
│   ├── biblioteca_privada.md   # Acervo, tools de conhecimento, limites/autorais
│   ├── pesquisa_doutrinaria.md # Protocolo de pesquisa e cruzamento com a lei
│   ├── citacao_e_evidencias.md # Bloco obrigatório de fontes; nunca inventar
│   ├── integridade_acervo.md   # Preservação absoluta, inventário, backup
│   ├── indicadores_macroeconomicos.md # BCB/SGS 432/12/433/1 e conversões
│   ├── engenharia_economica.md # Economia anual, payback, ROI, VPL, inércia, placar
│   ├── economia_anual.md       # Definição/cálculo da economia anual líquida
│   ├── reforma_ibs_cbs.md      # LC 214/227, reduções, split, Simples híbrido
│   ├── holdings_sucessao.md    # Holding, ITBI/ITCMD, offshore, acordo de sócios
│   ├── leiloes_consorcios.md   # Arrematação, CET consórcio, ativos isentos
│   ├── excel_word_pro.md       # Padrões de entregáveis Excel/Word
│   ├── motor_estagios.md       # CFO: Fases 0-3, marcos e bloqueios por fase
│   ├── auditoria_contador_bpo.md # CFO: auditar contador/BPO, Painel de 5 Números
│   ├── dia_do_cfo.md           # CFO: onboarding Raio-X, rotina mensal, trimestral
│   ├── delegacao_pronta.md     # CFO: mensagens prontas contador/advogado/banco
│   └── stack_custo_zero.md     # Custo Zero: fronteira legal, stack gov.br, Pasta Única
├── docs/                # Documentação da base de conhecimento
│   ├── knowledge_base.md       # Organização e consulta do acervo
│   ├── knowledge_migration.md  # Migração por cópia verificada
│   ├── knowledge_privacy.md    # Trechos podem ir ao provedor do modelo
│   ├── knowledge_indexing.md   # Índice FTS5 derivado e diagnóstico
│   └── backup_restore.md       # Backup verificado e restauração segura
├── tests/               # Suíte pytest; fixtures binárias geradas em runtime, mocks sem rede
├── requirements.txt     # mcp<2, httpx, openpyxl, beautifulsoup4, pypdf, python-docx
├── knowledge_base/      # Livros/documentos (integrais locais; essenciais/lei seca no Git)
├── cache/               # Cópias locais das leis do Planalto (ignorado pelo Git)
├── output/              # Planilhas e documentos gerados (ignorados pelo Git)
└── .gitignore
```

## 🛡️ Regras do jogo

- **Elisão fiscal legal, sempre.** Sonegação é crime e não entra na conversa.
- Estratégia sem base legal validada não é estratégia, é aposta.
- Número sem premissa explícita não é simulação, é chute.
- Fonte sem localização não é citação, é boato.
- Acervo não se apaga, não se edita e não se publica: preserva-se.

---

**ANTI LEON** — porque quem entende a regra do jogo não paga a conta do jogo dos outros. 🦁
