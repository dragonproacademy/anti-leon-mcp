# Padrões de Entregáveis Excel/Word — ANTI LEON

> Regra-mãe: entregável profissional é auditável. Quem recebe consegue refazer a conta, achar a premissa, ver a fonte e saber o que falta confirmar — sem perguntar ao autor. Número sem fonte, fórmula quebrada ou cláusula copiada sem adaptar destroem a credibilidade da estratégia inteira.

## 1. Princípios comuns (Excel e Word)

1. **Premissa explícita, nunca embutida:** alíquota, prazo, índice, valor de mercado e data-base aparecem escritos, com fonte e data da consulta.
2. **Sem número inventado:** dado ausente vira **[FALTA: ...]**; regra a validar vira **[CONFIRMAR: ...]**. Estimativa é rotulada como estimativa, com método.
3. **Uma fonte de verdade:** o mesmo número não é digitado em dois lugares. No Excel, célula de premissa referenciada; no Word, valor conferido contra a planilha na versão final.
4. **Data e versão em tudo:** data-base dos dados, data de emissão, versão (v1, v2) e o que mudou.
5. **Português direto:** frase curta, termo técnico explicado na primeira ocorrência, sem juridiquês decorativo nem promessa de resultado.
6. **Elisão legal:** documento descreve estrutura lícita, documental e prévia ao fato gerador. Nada de instrução para ocultar, simular ou retroagir documento.

## 2. Excel — estrutura da planilha de simulação

### 2.1 Abas padrão (nesta ordem)
| Aba | Conteúdo | Regra |
|---|---|---|
| `Capa` | Título, cliente/caso, objetivo, data-base, versão, autor, índice de abas, avisos ([FALTA]/[CONFIRMAR] pendentes) | Primeira tela que o cliente vê; sem conta escondida aqui |
| `Premissas` | Todas as entradas: valores, alíquotas, prazos, índices, taxas | **Único lugar de digitação**; célula de entrada destacada |
| `Simulacao` (ou nome do cenário-base) | Cálculo principal, fluxo mês a mês/ano a ano | Só fórmulas ligadas a `Premissas` |
| `Cenarios` | Base / otimista / estresse lado a lado | Mesma estrutura, premissas variadas por fórmula |
| `Sensibilidade` | Tabela de variação (ex.: preço x prazo, taxa x aporte) | Tabela de dados ou fórmulas, nunca digitado |
| `Conclusoes` | Resultado, recomendação, riscos, próximos passos, pendências | Responde "e daí?" em 1 tela imprimível |
| `Fontes` | Fonte de cada premissa: lei/artigo, edital, extrato, consulta, data | Link ou referência completa, sem encurtador opaco |

Planilha pequena pode fundir `Capa`+`Conclusoes`, mas nunca fundir premissa com cálculo.

### 2.2 Premissas separadas e nomeadas
- Blocos rotulados: **Dados do caso** (valores, datas), **Parâmetros fiscais** (alíquotas, limites, com lei e vigência), **Parâmetros de mercado** (CDI, IPCA, taxa de financiamento, com data da coleta), **Decisões do cliente** (aporte, prazo, margem mínima).
- Cada premissa: nome claro, valor, unidade (R$, %, meses), fonte ao lado, data. Ex.: `CDI (a.a.) | 10,40% | Banco Central, consulta 21/12/2026`.
- Nomear células-chave (Gerenciador de Nomes): `Aliquota_IR`, `Valor_Imovel`, `Prazo_Meses`. Fórmula legível audita mais rápido que `Premissas!$B$17`.
- Entrada = fundo amarelo-claro/borda; cálculo = branco; resultado-chave = destaque. Legenda na `Capa` e em `Premissas`. Nunca depender só de cor: rótulo também diz "(entrada)" quando houver risco de confusão.

### 2.3 Fórmulas vivas — nunca valor colado
- **Proibido:** colar resultado como valor, digitar total, "ajustar" célula de cálculo na mão, esconder ajuste em constante dentro da fórmula (`=A1*1.15` sem explicar o 15%).
- Constante inevitável (ex.: 12 meses) é aceitável; alíquota, taxa e percentual de cenário moram em `Premissas` e são referenciados.
- Referência absoluta/relativa conferida ao copiar: arrastar fórmula e testar 3 linhas (primeira, meio, última).
- Funções financeiras com sinal consistente: saída negativa, entrada positiva; `TIR/XIRR`, `VPL`, `PGTO` com taxa e período na mesma unidade (mensal x anual é o erro nº 1).
- Conversão de taxa por fórmula, não de cabeça: `=(1+taxa_anual)^(1/12)-1`.
- Arredondamento só na exibição (formato), não no cálculo, salvo regra fiscal/contratual que exija — aí usar `ARRED` e anotar o motivo.
- Erro visível é melhor que erro escondido: não usar `SEERRO(...,0)` para mascarar divisão por zero sem tratar a causa; se usar, comentar.
- Checagens automáticas: linha de conferência (soma das partes = total; saldo final = 0; diferença deve ser 0) com formatação condicional vermelha se ≠ 0.

### 2.4 Cenários e sensibilidade
- Mínimo 3 cenários quando houver incerteza relevante: **base** (premissas mais prováveis), **estresse** (preço menor, prazo maior, custo maior), **otimista** (sem euforia). Cada cenário declara o que muda em relação ao base.
- Sensibilidade nas 2 variáveis que mais mexem no resultado (ex.: deságio x prazo de revenda; taxa do consórcio x mês de contemplação). Tabela com resultado líquido e retorno anualizado, escala de cor sóbria.
- Ponto de equilíbrio explícito: lance máximo, aporte máximo, taxa mínima aceitável — o número que decide, destacado em `Conclusoes`.
- Comparador sempre presente: alternativa simples (CDI líquido, financiamento, não fazer nada) no mesmo prazo e desembolso. Estratégia complexa que não bate a simples é reprovada na própria planilha.

### 2.5 Formatação e impressão
- Moeda: `R$ #.##0,00` em detalhe; `R$ #.##0` em resumo de valores grandes (anotar "valores em R$"). Percentual com 2 casas (`0,00%`); taxa anual/mensal rotulada.
- Separador de milhar sempre; negativo entre parênteses ou com sinal, consistente.
- Cabeçalho de cada aba impressa: título do caso, aba, data-base, página. Área de impressão definida, orientação e escala testadas, títulos de linha/coluna repetidos.
- Congelar painéis, filtro em tabelas longas, largura de coluna sem `###`, texto quebrado onde necessário.
- Gráfico só se esclarecer: fluxo acumulado, comparação de cenários. Eixo rotulado com unidade, fonte abaixo, sem 3D nem cor neon.

### 2.6 Cabeçalho, fonte e trilha de auditoria
- Topo de `Simulacao`: objetivo em 1 frase, data-base, versão, link para premissas ("entradas em amarelo na aba Premissas").
- Cada bloco de cálculo tem título e, quando a regra é fiscal/legal, a referência: ex.: "Ganho de capital PF — tabela progressiva **[CONFIRMAR vigência]**".
- Comentário/nota em célula para decisão não óbvia (por que este prazo, por que esta taxa). Comentário não substitui `Fontes`.
- Proteger abas de cálculo contra edição acidental quando entregar a cliente, mantendo `Premissas` editável — e registrar a senha no processo interno, nunca só na cabeça de quem fez. **[FALTA]** se não houver onde registrar.

## 3. Word — padrões por tipo de documento

### 3.1 Formatação base (todos)
- Fonte legível (Calibri/Carlito ou serifada clássica em parecer/contrato), corpo 11–12, espaçamento 1,15–1,5, margens 2,5 cm, alinhamento justificado em texto corrido.
- Estilos, não formatação manual solta: Título 1/2/3 numerados automaticamente, corpo, citação, nota. Sumário automático em documento com mais de ~5 páginas.
- Cabeçalho: nome do caso/documento; rodapé: página X de Y, data, versão. Documento sem paginação não se assina nem se protocola.
- Valores por extenso junto ao numeral em contrato/parecer quando houver obrigação: "R$ 500.000,00 (quinhentos mil reais)".
- Datas por extenso em ato formal; prazos com termo inicial/final e regra de contagem quando relevante.

### 3.2 Parecer / memorando de estratégia
Estrutura padrão:
1. **Capa/resumo executivo** (½ página): pergunta, conclusão, números-chave, condição/pendência principal.
2. **Fatos e documentos analisados** — lista fechada; o que não foi visto entra como limitação.
3. **Premissas** — fiscais, de mercado, temporais, com fonte/data (espelho da planilha).
4. **Análise** — regra aplicável, aplicação ao caso, alternativas comparadas (inclusive não fazer), riscos e mitigação.
5. **Simulação resumida** — tabela extraída da planilha, com referência à aba/versão; nunca redigitar número divergente.
6. **Conclusão e próximos passos** — decisão pedida, responsável, prazo.
7. **Ressalvas** — vigência da lei na data, **[CONFIRMAR]** pendentes, necessidade de validação por advogado/contador quando aplicável.

Tom: afirmativo onde há base, condicional onde há pendência. "Economiza X" só com conta anexa; "pode economizar até X, se..." quando depende de premissa.

### 3.3 Minuta de contrato (ex.: holding, acordo de sócios, compra e venda)
- **Qualificação completa** das partes (nome, documento, endereço, representação e poderes) — campo ausente vira **[FALTA: CPF/endereço]**, nunca dado presumido.
- **Considerandos** curtos: contexto e objetivo lícito da estrutura.
- **Objeto e definições:** termos definidos uma vez, usados consistentemente (maiúscula inicial).
- **Cláusulas numeradas** (1, 1.1, 1.1.1), cada uma com título: objeto, capital/aportes, administração, deliberações e quóruns, distribuição, entrada/saída de sócio, valuation e preferência, não concorrência/confidencialidade quando cabível, obrigações fiscais/contábeis, prazo, resolução, penalidades proporcionais, solução de controvérsias, disposições gerais.
- **Anexos** listados e referenciados (relação de bens, avaliação, cronograma de aportes); anexo citado e ausente = defeito de entrega.
- **Assinatura:** local/data, assinaturas, testemunhas quando exigidas/recomendadas, rubrica nas páginas em via física, assinatura eletrônica com trilha verificável quando digital. Reconhecimento/registro conforme o ato (Junta Comercial, Registro de Imóveis) indicado como próximo passo, não presumido feito.
- Minuta é minuta: marca d'água ou cabeçalho "MINUTA — sujeita a revisão jurídica" até aprovação final. Nunca apresentar minuta como contrato vigente.

### 3.4 Notificação / carta formal
- Remetente, destinatário, data, assunto em 1 linha, referência (contrato/processo) quando houver.
- Corpo: fato, fundamento (cláusula/lei), pedido ou comunicação objetiva, prazo de resposta/cumprimento, consequência prevista, canal de resposta.
- Sem ameaça que não se pretende cumprir, sem imputação sem prova, sem dado pessoal desnecessário. Tom firme e verificável.
- Fecho com assinatura e identificação; guardar comprovante de envio/recebimento junto ao arquivo do caso.

### 3.5 Redline e revisão
- Revisão de documento de terceiro: **controle de alterações ligado** (inserções/exclusões visíveis) + comentários explicando cada mudança relevante (risco, custo, prazo). Não reescrever silenciosamente.
- Aceitar/rejeitar alterações só na versão final aprovada; guardar a versão redline e a limpa.
- Conferir remissões internas após editar ("cláusula 7.2" ainda existe?), numeração, anexos, definições órfãs e valores por extenso.
- Comparar versão final x anterior quando houver troca de arquivos (comparar documentos), em vez de confiar na memória.

## 4. Checklist de qualidade antes de entregar

**Números e premissas**
- [ ] Toda premissa tem fonte e data; alíquota/regra fiscal validada na vigência atual ou marcada **[CONFIRMAR]**.
- [ ] Nenhum número inventado, estimado sem rótulo ou copiado de caso anterior.
- [ ] Excel: fórmulas vivas, checagens zeradas, cenários/sensibilidade coerentes, comparador presente.
- [ ] Word x Excel: valores, datas e nomes idênticos nas versões finais.
- [ ] Totais conferidos por caminho independente (soma manual de amostra, ordem de grandeza).

**Texto e forma**
- [ ] Nomes, documentos, endereços copiados da fonte — não digitados de memória.
- [ ] Numeração de cláusulas/seções, sumário, paginação, anexos e remissões conferidos.
- [ ] Sem **[FALTA]/[CONFIRMAR]** esquecido sem destaque na capa/conclusões; pendência listada com dono e próximo passo.
- [ ] Ortografia, concordância, valores por extenso, datas e prazos revisados em leitura final (idealmente após pausa).
- [ ] Arquivo abre sem erro, imprime legível, sem aba oculta esquecida, sem comentário interno indevido para o cliente.

**Risco e conformidade**
- [ ] Estratégia descrita como elisão lícita e documental; nenhum passo depende de ocultação/simulação/retroação.
- [ ] Riscos, custos e alternativa simples apresentados — não só o benefício.
- [ ] Ressalva de validação profissional quando o caso exigir (advogado, contador, avaliador).
- [ ] Dado pessoal só o necessário; documento do cliente não reaproveitado em outro caso.

Se qualquer item crítico falhar, entregar como **rascunho sinalizado** ou segurar a entrega — nunca maquiar pendência com formatação bonita.

## 5. Nomenclatura de arquivos em `output/`

Padrão: `AAAA-MM-DD_cliente-ou-caso_tipo-descricao_vN.ext` — minúsculas, sem acento/espaço, hífen dentro do bloco, sublinhado entre blocos.

Exemplos:
- `output/2026-12-21_familia-silva_simulacao-leilao-imovel_v2.xlsx`
- `output/2026-12-21_familia-silva_parecer-holding-patrimonial_v1.docx`
- `output/2026-12-21_familia-silva_minuta-acordo-socios_v3-redline.docx`
- `output/2026-12-21_familia-silva_notificacao-locatario_v1.pdf`

Regras:
- Versão sobe a cada envio externo; nunca sobrescrever versão já enviada ao cliente.
- PDF é a via de leitura/assinatura; XLSX/DOCX editável acompanha quando o cliente precisa mexer em premissa ou cláusula.
- Nome de cliente/caso consistente com a pasta do caso; sem dado sensível desnecessário no nome do arquivo (nada de CPF no filename).
- Rascunho interno fora de `output/` ou com sufixo `_rascunho`; `output/` é só entregável.
- Ao entregar, listar no relatório: arquivo, versão, o que mudou, pendências **[FALTA]/[CONFIRMAR]** que restaram.
