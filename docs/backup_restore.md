# Backup e Restauração

O acervo é insubstituível no curto prazo e caro de reconstruir no longo. Backup aqui não é paranoia: é a diferença entre incidente e perda. Regras de preservação em `../references/integridade_acervo.md`.

## O que entra no backup

| Item | Backup? | Motivo |
|---|---|---|
| `knowledge_base/` inteira (livros, lei seca, materiais, essenciais, `INDEX.md`) | **Sim, obrigatório** | É o patrimônio; integrais não estão em repositório público |
| Manifesto de hashes (SHA-256) do acervo | **Sim** | Prova de integridade da cópia e da restauração |
| `references/`, `SKILL.md`, `README.md`, `docs/`, `CHANGELOG.md`, `AGENTS.md` | Sim (via Git quando versionado + cópia) | Metodologia do projeto |
| `server.py`, `requirements.txt` | Sim (via Git) | Código do servidor |
| Índice FTS5 | Opcional | Derivado; reconstrói com `indexar_biblioteca_privada` |
| `cache/` de leis | Opcional | Reconstruível via Planalto; útil para operação offline imediata |
| `output/` (entregáveis) | Conforme o caso | Pode conter dado de cliente: backup com a mesma cautela de privacidade |
| `.venv/` | Não | Recriável a partir de `requirements.txt` |

## Onde e com que frequência

- **Pelo menos uma cópia fora da máquina de trabalho** (disco externo, NAS ou nuvem privada do dono). Livro integral protegido e dado de cliente **não** vão para repositório público nem serviço de terceiros sem decisão consciente do dono (ver `knowledge_privacy.md`).
- **Gatilhos de backup:** entrada de material novo no acervo; antes de migração ou operação em lote; rotina periódica (sugestão: mensal, junto ao Dia do CFO).
- **Retenção:** manter mais de uma geração (ex.: atual + anterior) para o caso de a cópia nova nascer de uma origem já danificada sem ninguém notar.

## Como fazer (procedimento)

1. Rode `verificar_integridade_biblioteca` na origem; divergência se reporta antes de copiar (backup de acervo divergente preserva a divergência).
2. Gere/atualize o manifesto de hashes (SHA-256) de `knowledge_base/`.
3. Copie a pasta inteira para o destino de backup preservando bytes (sem conversão de fim de linha, sem "otimização").
4. **Verifique a cópia:** contagem de arquivos, tamanhos e hashes conferem com o manifesto. Sem essa conferência, não há backup — há uma cópia presumida.
5. Registre data, destino e resultado da verificação (nota simples junto ao backup ou no controle do dono).

## Restauração

1. **Diagnostique antes:** o que falta/divergiu, desde quando, qual o backup íntegro mais recente. Não restaure por cima no escuro — isso destrói a evidência e pode sobrescrever arquivo bom com cópia velha.
2. Restaure para uma **pasta separada** (ex.: `knowledge_base_restaurado/`), nunca direto sobre o acervo em uso.
3. Verifique a pasta restaurada contra o manifesto (contagem, tamanhos, hashes) e rode `verificar_integridade_biblioteca`.
4. Compare restaurado × atual: o que só existe em um dos lados é decisão do dono, arquivo a arquivo quando houver dúvida.
5. Com autorização do dono, promova a cópia restaurada a oficial, reindexe (`indexar_biblioteca_privada`), faça buscas de controle e gere novo backup do estado restaurado.

## Teste de restauração

Backup nunca testado é hipótese. Periodicamente (sugestão: na revisão trimestral), restaure o backup mais recente em pasta temporária, confira hashes e faça uma busca de controle. Se o teste falhar, o problema é o processo de backup — corrija antes de precisar dele de verdade.
