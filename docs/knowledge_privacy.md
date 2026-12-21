# Privacidade da Base de Conhecimento

O que acontece com o conteúdo da biblioteca privada quando ela é consultada por um agente de IA — sem romantizar: **"local" descreve onde os arquivos moram, não necessariamente para onde os trechos viajam.**

## O fluxo real de uma consulta

1. Os arquivos de `knowledge_base/` ficam na máquina do dono; o servidor MCP roda localmente (stdio).
2. Ao pesquisar, a tool recupera **trechos** relevantes (com arquivo e página/seção) e os devolve ao cliente MCP/agente.
3. O agente, para raciocinar e responder, normalmente envia esses trechos — junto com a pergunta e o contexto da conversa — **ao provedor do modelo de linguagem** que o opera (por exemplo, o provedor do cliente MCP em uso).
4. Portanto: **trechos da biblioteca podem sair da máquina e ser processados pelo provedor do modelo**, sujeitos aos termos, retenção e políticas desse provedor e da conta/plano em uso.

O mesmo vale para documentos do cliente colados na conversa (DRE, contratos) e para entregáveis gerados a partir deles.

## Consequências práticas

| Decisão | Orientação |
|---|---|
| O que entra no acervo | Só material que o dono aceita ver circular em trechos pelo provedor do modelo. Documento sensível de cliente não entra sem decisão consciente e, quando aplicável, consentimento |
| Livros protegidos | Integrais permanecem locais e não versionados/publicados; trechos curtos recuperados para análise seguem o fluxo acima — mais um motivo para citação curta e paráfrase como padrão |
| Dados pessoais | Minimizar: não indexar CPF, dados bancários ou documentos pessoais desnecessários; anonimizar quando o conteúdo analítico não depende da identidade |
| Escolha do provedor/plano | Verificar termos de retenção/treinamento do provedor e do plano (contas corporativas costumam ter garantias diferentes de contas gratuitas) antes de usar o acervo com material sensível |
| Compartilhamento de respostas | Resposta com trecho citado carrega o trecho: ao encaminhar parecer/entregável, confira se a citação pode circular naquele destino |

## O que o projeto faz para reduzir exposição

- Busca devolve **trechos localizados**, não arquivos inteiros: só o relevante entra no contexto do modelo.
- Notas "essencial" originais permitem responder muita coisa sem recuperar trecho de obra protegida.
- Índice FTS5 e catálogo são derivados locais; não são enviados a terceiros pelo servidor.
- Nenhuma tool do projeto publica, sincroniza ou faz upload do acervo por iniciativa própria. Backup/migração são operações do dono (ver `backup_restore.md` e `knowledge_migration.md`), e o destino do backup deve respeitar a mesma análise de privacidade.

## O que o projeto não garante

- Não controla retenção, treinamento ou suboperadores do provedor do modelo escolhido pelo usuário.
- Não transforma consulta via agente em sigilo profissional; sigilo de advogado/contador depende da relação profissional concreta, não da ferramenta.
- Não anonimiza automaticamente trechos recuperados.

Na dúvida sobre um material: não coloque no acervo, ou coloque uma nota original anonimizada. Acervo bom é acervo que o dono pode consultar sem medo do fluxo.
