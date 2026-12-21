# 🦁 ANTI LEON — Inteligência Tributária, Blindagem Patrimonial e Engenharia Financeira

> **O leão ruge. A gente calcula, planeja e passa por cima — dentro da lei.**

O **ANTI LEON** é um servidor **MCP (Model Context Protocol)** local que transforma seu agente de IA (Antigravity, Claude Code ou qualquer cliente MCP) num estrategista tributário sênior: reforma tributária, elisão fiscal legal, holdings, blindagem patrimonial, simulação de IBS/CBS e Split Payment, radar de notícias fiscais e planilhas de impacto prontas para decisão.

Enquanto o governo inventa imposto novo com nome bonito e a oposição faz live indignada, o ANTI LEON faz o que importa: **número, lei e fluxo de caixa**. Sem sonegação, sem achismo, sem conversa de contador que só entrega guia pra pagar.

---

## ⚔️ O que ele faz

| Funcionalidade | O que entrega |
|---|---|
| **Consulta à legislação oficial** | Busca trechos direto no texto do Planalto: LC 214/2025, LC 227/2026 e CTN (Lei 5.172/1966) |
| **Radar de notícias fiscais** | Monitora Reuters, Valor Econômico e InfoMoney via Google News RSS |
| **Simulador da Reforma Tributária** | Impacto do IVA Dual (IBS + CBS), créditos B2B, Split Payment e diferença mensal/anual no caixa |
| **Planilha Excel dinâmica** | `.xlsx` com fórmulas vivas: mudou a premissa, o impacto recalcula sozinho |
| **Biblioteca privada (RAG local)** | Busca nos livros/documentos de `knowledge_base/` (`.md`, `.txt`, `.pdf`) e devolve o trecho com arquivo e página |
| **Documento Word** | `.docx` formatado (parecer, minuta, notificação) gerado em `output/` |
| **Indicadores BCB ao vivo** | Selic, CDI, IPCA acumulado 12m e Dólar PTAX direto da API do Banco Central |
| **Cache de leis** | Cópia local das leis do Planalto em `cache/` — se o portal cair, a consulta responde do cache com data |
| **Skill multi-referência** | Guias modulares em `references/` (reforma, holdings/sucessão, leilões/consórcios, Excel/Word + módulo CFO) carregados só quando o tema pede |
| **CFO Pessoal / Family Office Digital** | Torre de controle para quem começa do zero: motor de estágios Fases 0–3, onboarding Raio-X + Plano de 90 Dias, Dia do CFO mensal, auditoria de contador/BPO e mensagens prontas de delegação |
| **Operação Custo Zero** | Caixa curto sem escritório caro: fronteira legal sozinho × profissional (MEI dispensado de contador, ME/EPP com carimbo obrigatório), stack gratuita gov.br/celular e Pasta Única de 15 min/mês que derruba honorário |
| **Persona ANTI LEON** | Prompt pronto com postura capitalista, pró-mercado e foco 100% em elisão fiscal legal |
| **Base de conhecimento local** | Seus livros, PDFs e documentos em `knowledge_base/` têm prioridade nas respostas |

## 🧰 Tools (ferramentas MCP)

### `consultar_legislacao_oficial`
Consulta o texto oficial de leis tributárias no Portal do Planalto e retorna os trechos que contêm o termo buscado.

- `termo_busca` *(obrigatório)* — ex.: `"split payment"`, `"crédito presumido"`, `"alíquota zero"`
- `lei` — `LC_214_2025` (padrão) · `LC_227_2026` · `CTN_5172`

> Exemplo de pedido ao agente: *"Consulta na LC 214 o que ela diz sobre split payment."*

### `radar_noticias_reuters`
Monitora notícias recentes de economia e tributação (Reuters, Valor, InfoMoney).

- `tema` — padrão: `"reforma tributaria impostos economia Brasil"`
- `limite` — padrão: `6` notícias

> Exemplo: *"Roda o radar de notícias sobre IBS e CBS hoje."*

### `simular_reforma_tributaria`
Simula o impacto do IVA Dual e do Split Payment no caixa da empresa. Retorna débito, crédito, imposto líquido, retenção estimada do split, diferença mensal/anual e variação percentual da carga.

- `faturamento_mensal` *(obrigatório)*
- `insumos_com_credito_mensal` *(obrigatório)* — compras de fornecedores que geram crédito
- `folha_pagamento_mensal` *(obrigatório)* — folha **não** gera crédito no IVA
- `aliquota_atual_efetiva_pct` — padrão: `11.33`
- `aliquota_iva_dual_pct` — padrão: `28.0` (cenário de IVA cheio; em 2027 use `10.5`)
- `reducao_setorial_pct` — padrão: `0.0` (reduções da LC 214/2025)

> Exemplo: *"Simula a reforma pra faturamento de 100 mil, insumos de 40 mil e folha de 25 mil."*

### `gerar_planilha_simulador_excel`
Gera uma planilha `.xlsx` formatada, com fórmulas dinâmicas de comparativo de impacto, em `output/`.

- `nome_empresa` *(obrigatório)*
- `faturamento_mensal`, `insumos_mensal`, `folha_mensal` *(obrigatórios)*
- `aliquota_atual_pct` — padrão: `11.33`
- `aliquota_iva_pct` — padrão: `28.0`

> Exemplo: *"Gera a planilha do simulador pra minha empresa com esses números."*

### `consultar_biblioteca_privada`
Busca um termo nos arquivos de `knowledge_base/` (`.md`, `.txt`, `.pdf` via `pypdf`) e retorna os trechos com nome do arquivo e página (marcador `<!-- página N -->` nos `.md` convertidos) ou seção. Se nada for encontrado, diz — nunca inventa trecho.

- `termo` *(obrigatório)* — ex.: `"propósito negocial"`, `"desconsideração"`
- `limite` — padrão: `5` trechos

> Exemplo: *"Consulta na biblioteca o que os livros dizem sobre propósito negocial."*

### `gerar_documento_word`
Gera um `.docx` formatado em `output/` a partir de markdown simples (`#`/`##`/`###` headings, `-` listas, `1.` listas numeradas, parágrafos). Ideal para pareceres, minutas de holding e notificações.

- `titulo` *(obrigatório)*
- `conteudo_markdown_simples` *(obrigatório)*
- `nome_arquivo` *(obrigatório)* — ex.: `"parecer-holding-familiar"`

> Exemplo: *"Gera o parecer em Word com esse conteúdo."*

### `consultar_indicadores_bcb`
Consulta a API aberta do Banco Central (`api.bcb.gov.br`, séries SGS): **Selic meta** (432), **CDI** (12), **IPCA acumulado 12 meses** (433) e **Dólar PTAX venda** (1), com data e fonte. Se a rede bloquear alguma série, informa o erro sem inventar valor.

> Exemplo: *"Puxa Selic, CDI e IPCA do BCB antes de calcular o consórcio."*

### Cache de leis
`consultar_legislacao_oficial` salva a cópia da lei em `cache/` na primeira consulta bem-sucedida. Se o Planalto estiver lento/fora do ar, a resposta vem do cache, identificando a data do download. A pasta `cache/` está no `.gitignore`.

### Prompt `anti_leon_persona`
Carrega no agente a persona completa: estrategista tributário sênior, engenheiro financeiro, especialista em blindagem patrimonial, com sátira ácida sobre a voracidade fiscal e foco absoluto em **elisão fiscal legal** (LC 214/2025, LC 227/2026), proteção societária e fluxo de caixa.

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

---

## 💡 Dicas de uso

- **Alimente a base:** jogue livros, PDFs, contratos e planilhas do cliente em `knowledge_base/` — a metodologia prioriza esses documentos antes de qualquer busca externa.
- **2027 não é 28%:** na transição, a CBS de referência é 10,5% (10,4% com a redução) e o IBS é 0,1%. Rode a simulação com `aliquota_iva_dual_pct=10.5` para 2027 e com `28` para o cenário de IVA cheio. ICMS/ISS continuam existindo na transição — não confunda com carga total.
- **Crédito é arma:** a simulação mostra na hora quanto vale comprar de fornecedor que gera crédito. Use isso para renegociar fornecedor informal/Simples sem crédito.
- **Folha pesa:** mão de obra não gera crédito no IVA. Se o peso da folha no faturamento for alto, o impacto da reforma morde mais forte — o simulador expõe esse número.
- **Valide antes de afirmar:** peça ao agente para confirmar artigo e alíquota com `consultar_legislacao_oficial` antes de qualquer recomendação. Opinião sem lei é só barulho.
- **Planilha é entregável:** gere o `.xlsx`, ajuste as premissas nas células de entrada e apresente o comparativo. As fórmulas são vivas.
- **Saída organizada:** planilhas geradas caem em `output/` e já estão no `.gitignore` — dado de cliente não vai para o Git.
- **Começando do zero?** Peça o onboarding Raio-X: 6 dados, classificação na Fase 0–3 e Plano de 90 Dias. O ANTI LEON bloqueia estrutura fora da sua fase (holding sem patrimônio é queimar caixa).
- **Dia do CFO:** 1× por mês, jogue extratos/DRE/guias e saia com o Painel de 5 Números, o valor exato do aporte e as mensagens prontas para contador/advogado/banco — delegação sem ficar cego.
- **Caixa curto? Operação Custo Zero:** MEI roda sem contador por lei; ME/EPP paga só o carimbo técnico em plano online básico. Stack oficial gratuita (App MEI, NFS-e nacional, e-CAC/DTE, assinatura gov.br, Registrato) + Pasta Única mensal de 15 minutos — organização você faz de graça, profissional só onde a lei exige.

## 📁 Estrutura do projeto

```text
anti-leon-mcp/
├── server.py            # Servidor MCP (FastMCP) com 7 tools + persona
├── SKILL.md             # Persona, triagem, Blindagem CARF, Raio-X, CFO/Family Office
├── references/          # Guias modulares da skill
│   ├── reforma_ibs_cbs.md      # LC 214/227, reduções, split, Simples híbrido
│   ├── holdings_sucessao.md    # Holding, ITBI/ITCMD, offshore, acordo de sócios
│   ├── leiloes_consorcios.md   # Arrematação, CET consórcio, ativos isentos
│   ├── excel_word_pro.md       # Padrões de entregáveis Excel/Word
│   ├── motor_estagios.md       # CFO: Fases 0-3, marcos e bloqueios por fase
│   ├── auditoria_contador_bpo.md # CFO: auditar contador/BPO, Painel de 5 Números
│   ├── dia_do_cfo.md           # CFO: onboarding Raio-X, rotina mensal, trimestral
│   ├── delegacao_pronta.md     # CFO: mensagens prontas contador/advogado/banco
│   └── stack_custo_zero.md     # Custo Zero: fronteira legal, stack gov.br, Pasta Única
├── requirements.txt     # mcp<2, httpx, openpyxl, beautifulsoup4, pypdf, python-docx
├── knowledge_base/      # Livros/documentos (integrais locais; essenciais no Git)
├── cache/               # Cópias locais das leis do Planalto (ignorado pelo Git)
├── output/              # Planilhas e documentos gerados (ignorados pelo Git)
└── .gitignore
```

## 🛡️ Regras do jogo

- **Elisão fiscal legal, sempre.** Sonegação é crime e não entra na conversa.
- Estratégia sem base legal validada não é estratégia, é aposta.
- Número sem premissa explícita não é simulação, é chute.

---

**ANTI LEON** — porque quem entende a regra do jogo não paga a conta do jogo dos outros. 🦁
