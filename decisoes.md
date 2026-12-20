# Registro de Decisões do Projeto - Vitaliza (Módulo 2)

Este repositório adota o padrão **ADR (Architecture Decision Records)** para registrar as escolhas metodológicas, de negócios, engenharia de dados e modelagem adotadas pela equipe.

Como o projeto é desenvolvido de forma concorrente por **5 integrantes e múltiplos agentes de IA** em diferentes branches e worktrees, cada decisão é mantida em um arquivo isolado na pasta [`decisoes/`](decisoes/), eliminando conflitos de merge no Git e garantindo rastreabilidade completa de autoria.

---

## Índice Executivo de Decisões

| ID | Título da Decisão | Data | Autor(a) / Responsável | Branch / Worktree | Status | Documento Detalhado |
|:---:|:---|:---:|:---|:---:|:---|:---:|
| **001** | Política de Imutabilidade dos Dados Brutos | 22/10/2026 | Gabriele Batalha / Equipe | `dev` | Aprovada / Implementada | [ADR 001](decisoes/001-politica-imutabilidade-dados-brutos.md) |
| **002** | Governança e Segurança do Repositório | 22/10/2026 *(rev. 12/12/2026)* | Gabriele Batalha / Equipe | `dev` | Aprovada / Implementada | [ADR 002](decisoes/002-governanca-seguranca-repositorio.md) |
| **003** | Metodologia de Faturamento de Setembro de 2026 | 22/10/2026 | Gabriele Batalha / Equipe | `dev` | Aprovada / Implementada | [ADR 003](decisoes/003-metodologia-faturamento-setembro-2026.md) |
| **004** | Auditoria de Dados Brutos e Tratamento de Inconsistências | 22/10/2026 | Gabriele Batalha / Equipe | `dev` | Aprovada / Implementada | [ADR 004](decisoes/004-auditoria-dados-brutos-inconsistencias.md) |
| **005** | Diretrizes Metodológicas de Modelagem Preditiva e Hipóteses | 25/10/2026 *(rev. 12/12/2026)* | Gabriele Batalha / Equipe | `dev` | Aprovada / Implementada | [ADR 005](decisoes/005-diretrizes-modelagem-e-hipoteses.md) |
| **006** | Metodologia e Resultados da EDA e Portfólio de Hipóteses MECE | 25/10/2026 *(rev. 01/11/2026)* | Gabriele Batalha / Equipe | `dev` | Aprovada / Implementada | [ADR 006](decisoes/006-eda-e-portfolio-hipoteses-mece.md) |
| **007** | Diretrizes Técnicas da Auditoria de Qualidade de Dados (12 Tabelas) | 29/10/2026 | Gabriele Batalha / Agente 2 | `cluster-v1` | Aprovada / Implementada | [ADR 007](decisoes/007-auditoria-qualidade-12-tabelas.md) |
| **008** | Consolidação do Guia de Artefatos (Semanas 5 e 10) e Premissas Oficiais do Case | 01/11/2026 | Gabriele Batalha / Gemininha | `dev` | Aprovada / Implementada | [ADR 008](decisoes/008-guia-artefatos-e-premissas-oficiais-case.md) |
| **009** | Pipeline de Limpeza pelas 5 Dimensões da Qualidade de Dados e Reconciliação da Aula 2 | 01/11/2026 | Gabriele Batalha / Antigravity AI | `dev` | Aprovada / Implementada | [ADR 009](decisoes/009-pipeline-5-dimensoes-qualidade-aula2.md) |
| **010** | EDA Parte 2 — Churn e Marcos de 2026 | 05/11/2026 | Igor / Codex | `codex/plano-mestre-vitaliza` | Implementada | [ADR 010](decisoes/010-eda-parte2-churn-marcos-2026.md) |
| **011** | Segmentação Não Supervisionada dos Pagantes Ativos | 05/11/2026 | Igor / Codex | `codex/plano-mestre-vitaliza` | Implementada | [ADR 011](decisoes/011-segmentacao-pagantes-ativos.md) |
| **012** | Personas Empíricas e Priorização Experimental | 08/11/2026 | Igor / Codex | `dev` | Documentada; piloto não executado | [ADR 012](decisoes/012-personas-e-priorizacao-semana5.md) |
| **013** | Sensibilidade, Incerteza e Fechamento Local da Semana 5 | 08/11/2026 | Igor / Codex | `dev` | Implementada | [ADR 013](decisoes/013-validacao-e-mini-deck-semana5.md) |
| **014** | Arquitetura Medalhão para a Camada de Dados | 04/11/2026 *(rev. 12/12/2026)* | Igor / Codex | `codex/plano-mestre-vitaliza` | Aprovada | [ADR 014](decisoes/014-arquitetura-medalhao-dados.md) |
| **015** | Gate de Reprodutibilidade Bronze → Prata | 04/11/2026 | Igor / Codex | `codex/plano-mestre-vitaliza` | Implementada | [ADR 015](decisoes/015-gate-reprodutibilidade-bronze-prata.md) |
| **016** | Registro Consolidado de Limpeza e Tratamento de Dados | 05/11/2026 | Igor / Codex | `codex/plano-mestre-vitaliza` | Implementada | [ADR 016](decisoes/016-registro-tratamentos-dados.md) |
| **017** | EDA sobre Prata e Publicação Condicionada à Comparação | 08/11/2026 | Igor / Codex | `dev` | Implementada | [ADR 017](decisoes/017-engenharia-prata-e-comparacao-resultados.md) |
| **018** | Segmentação sobre a Base Inteira de Clientes | 11/11/2026 | Lorena | `dev` | Proposta histórica (consolidada pela ADR 020) | [ADR 018](decisoes/018-segmentacao-base-inteira.md) |
| **019** | Personas k=3 da Base Inteira e Deck Executivo | 11/11/2026 | Lorena | `dev` | Proposta histórica (consolidada pela ADR 020) | [ADR 019](decisoes/019-personas-k3-deck-executivo.md) |
| **020** | Consolidação Temporal e Editorial da Semana 5 | 12/11/2026 | Igor / Codex | `dev` | Implementada | [ADR 020](decisoes/020-consolidacao-temporal-semana5.md) |
| **021** | Fechamento e Pacote de Entrega da Semana 5 | 12/11/2026 | Igor / Codex | `dev` | Implementada | [ADR 021](decisoes/021-fechamento-pacote-entrega-semana5.md) |
| **022** | Resolução Mestre em Leitura Consolidada | 12/11/2026 | Igor / Codex | `dev` | Implementada (alteração documental) | [ADR 022](decisoes/022-resolucao-mestre-consolidada.md) |
| **023** | Alinhamento Explícito do Mestre ao Guia da Semana 5 | 12/11/2026 | Igor / Codex | `dev` | Implementada (alteração documental) | [ADR 023](decisoes/023-alinhamento-mestre-guia-semana5.md) |
| **024** | Auditoria e Correções do Deck Executivo | 12/11/2026 | Lorena | `dev` | Proposta (aguardando discussão com o time) | [ADR 024](decisoes/024-auditoria-deck-executivo.md) |
| **025** | Renomeação do Segmento para Praticante Indoor Regular | 12/12/2026 | Gabriele Batalha / Antigravity AI | `dev` | Aprovada / Implementada | [ADR 025](decisoes/025-renomeacao-segmento-praticante-indoor-regular.md) |
| **026** | Preservação do Histórico Antigo do Git (Sem `git filter-repo`) | 12/12/2026 | Gabriele Batalha / Equipe | `dev` | Aprovada / Implementada | [ADR 026](decisoes/026-preservacao-historico-git-sem-filter-repo.md) |
| **027** | Manutenção da População em 84 Dias (Opção A) e Refinamento da Etapa 4 | 12/12/2026 | Gabriele Batalha / Equipe | `dev` | Aprovada / Implementada | [ADR 027](decisoes/027-populacao-segmentacao-84d-refinamento-etapa4.md) |
| **028** | Simulador local de retenção | 13/12/2026 | Codex a pedido de Igor | `dev` | Protótipo local | [ADR 028](decisoes/028-simulador-local.md) |
| **029** | XGBoost para ordenar o piloto | 13/12/2026 | Codex a pedido de Igor | `dev` | Local | [ADR 029](decisoes/029-modelo-piloto.md) |
| **030** | Teste de prevenção e retorno incremental | 13/12/2026 | Codex a pedido de Igor | `dev` | Proposta | [ADR 030](decisoes/030-piloto-retencao.md) |
| **031** | Ficha integrada e API local de inferência | 13/12/2026 | Codex a pedido de Igor | `dev` | Local | [ADR 031](decisoes/031-api-local.md) |
| **032** | Validação por perfil, custos e demonstração privada | 14/12/2026 | Codex a pedido de Igor | `dev` | Local | [ADR 032](decisoes/032-validacao-e-demonstracao.md) |
| **033** | Fonte única v1, validação do piloto e pacote da Semana 10 | 17/12/2026 | Codex a pedido de Igor | `dev` | Local, estratégia sob revisão do grupo | [ADR 033](decisoes/033-fechamento-semana10-v1.md) |
| **034** | Narrativa executiva e demonstração do Gemini | 17/12/2026 | Codex a pedido de Igor | `dev` | Implementada localmente | [ADR 034](decisoes/034-narrativa-conselho-e-demo-gemini.md) |
| **035** | Revisão rumo à nota 10: piloto separado da escala, afirmações do deck corrigidas, política de contato e sensibilidade de A | 20/12/2026 | Claude Code a pedido de Igor | `dev` | Implementada localmente · aguarda grupo | [ADR 035](decisoes/035-revisao-nota10-piloto-escala.md) |
| **036** | Sinais comportamentais TreeSHAP, calibração Platt OOF, retry no Gemini e UX corporativa | 20/12/2026 | Gabriele Batalha / Equipe Tech | `dev` | Implementada localmente · aguarda aprovação no PR | [ADR 036](decisoes/036-calibracao-treeshap-comportamental-ux-nota10.md) |
| **037** | Experimento completo Objetivo 5 / Aula 5: extração JSON tipada via Gemini (2 rodadas + ablação XGBoost) | 20/12/2026 | Gabriele Batalha / Equipe Tech | `dev` | Implementada localmente · aguarda aprovação no PR | [ADR 037](decisoes/037-experimento-extracao-json-aula5-objetivo5.md) |

---

## Como registrar uma nova decisão

1. Crie um novo arquivo na pasta `decisoes/` seguindo a nomenclatura `NNN-titulo-sucinto.md` (utilize o modelo em [`decisoes/TEMPLATE.md`](decisoes/TEMPLATE.md)).
2. Preencha os campos obrigatórios: **Data**, **Autor(a)**, **Branch/Worktree**, **Status**, **Contexto**, **Decisão** e **Consequências**.
3. Adicione uma linha em ordem numérica na tabela acima com o link para o novo arquivo.
