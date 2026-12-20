# ADR 032 — Validação por perfil e demonstração privada

- **Data** 14/12/2026
- **Autor** Codex a pedido de Igor
- **Branch** dev
- **Status** Implementada localmente. Lançamento e campanha em avaliação.

## Contexto
Os critérios de Negócios e Tecnologia avaliam a defesa dos erros e do ROI, a personalização real e a navegabilidade. Uma prévia escrita por regra dificultava a reprodução pelo professor. O projeto ativo no gcloud não foi identificado como pertencente à Vitaliza.

## Decisão
Usar D001, D004 e D006 na demonstração fictícia. D001 conecta modelo, Gemini e Conselho. Manter XGBoost e corte experimental de 20%. Medir os falsos negativos indoor separadamente, sem mudar a política com base na própria janela de seleção. Manter o cenário local de infraestrutura incremental zero e simular custo adicional na planilha. Conferir faturas antes da escala.

## Evidências e limites
O [notebook 18](../notebooks/18_semana10.ipynb) compara árvore, modelos de conjunto e sinais de texto. A extração por IA exige revisão humana, sem inferir respostas por IA. A ficha permanece somente na máquina do grupo. Rodar Iniciar Revisao.cmd. A revisão não autoriza transmissão externa.

## Alternativas e consequências
Evitar publicar a carteira e o diretório raiz. A preparação para nuvem usa somente os seis perfis fictícios. API com chaves individuais representadas por hashes, web privada via IAP a configurar no projeto confirmado. Não atribuir decisão do grupo nem descrever como implantado antes de comprovar. Ver [implantação](../deploy/README.md).

## Revisão pelo grupo
Registrar autor, revisor, data, evidência, objeções e decisão sobre os tópicos de corte, permanência, elegibilidade, uso do Gemini e proteção de dados. A aprovação humana permanece em aberto.
