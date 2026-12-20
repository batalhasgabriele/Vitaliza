# Semana 10 · Plano de intervenção e aplicativo

17/12/2026 · branch `dev` · G09 · Antonio Stocche, Gabriele Batalha, Igor Oliveira, Lorena Ferreira e Lorena Sapori.

Usar exclusivamente o **case Vitaliza v1**. O [feedback do professor Fábio](../feedback-professores/feedback_negocios.md) e a orientação de Igor em 17/12 fixam essa regra. Ela vale para números, premissas, custos, segmentos e artefatos. As aulas orientam o método e o formato. O planejamento de 15/12 pode ser consultado no histórico da branch em `7ed04ac`.

**Controle da equipe.** Atualizar este painel a cada etapa. Antes de encaminhar à main ou ao Drive, concluir revisão cruzada e aprovação do grupo. O trabalho atual é local. O guia de projeto, páginas 4 a 7 e 10, informa 20/12 às 23h59. O roteiro da disciplina aponta 18/12. Trabalhar com 18/12 como meta interna e conferir a atividade na Adalove.

## 1. Onde está a entrega

Na máquina de preparação, [ENTREGA](../saidas/semana10/ENTREGA/) contém o índice, seis slides em HTML e PDF, a planilha de quatro abas, os anexos em PDF e o pacote técnico. O ZIP inclui app, API, modelo, seis registros fictícios, exemplos, notebook com saídas e agregados. Não usar a raiz do repositório como pasta pública.

## 2. Evidências por critério do guia

| Área e peso | Evidência para conferir | O que defender |
|---|---|---|
| Negócios · estratégia 40% | Slides 1–4, anexos C e D | Os segmentos explicam o convite. O plano e a renovação limitam a ação. Risco ordena a fila. Só a comparação com controle mede ganho. |
| Negócios · finanças 40% | Slide 5, anexo E, quatro abas da planilha | Custo de uma onda, margem após taxas e serviço, IA, 0/2/4,0485 pontos de ganho, sensibilidade e prazo de retorno. CAC fora do benefício. |
| Negócios · alinhamento 20% | Slide 5 e capturas do anexo C | Três decisões da carteira. Mensagem local por regras para V05196 e geração Gemini em D001 sintético. A evidência do Gemini e a da carteira são separadas. |
| Tecnologia · modelo 40% | [Notebook 18](../notebooks/18_semana10.ipynb), blocos 2, 4, 4B, 5 e 7 | Seleção temporal com reutilização de julho, curva precisão e cobertura, erros, calibração Platt OOF (Brier 0,0955 < 0,0987), regularização, TreeSHAP limpo e comparação das fontes não estruturadas. |
| Tecnologia · integração 40% | [Aplicativo](../app/app.py), [Motor](../app/motor.py), [Gemini](../app/gemini.py) e exemplos | Sinais comportamentais TreeSHAP (sem constantes contratuais), briefing sem plano/PII, 1 retry automático somando tokens e 8/8 exemplos vigentes aprovados nos guardrails. A revisão humana continua necessária. |
| Tecnologia · adequação 20% | [Manual](../notebooks/17_app_local.md), [Guia Técnico](guia_tecnico_semana10.md), API, Postman e testes | Tela de decisão com seletor Onda 1 × Onda 2 (Indoor 15%), simulador What-If, controle acumulado de custo de IA, `pytest` direto via `pyproject.toml` e justificativa Streamlit vs. Marimo na ADR 028. |

## 3. Painel de execução

| Etapa | Situação em 17/12 | Evidência e próximo controle |
|---|---|---|
| 0 · Ambiente | Conferido localmente | Python 3.13, modelo congelado, 14.753 pagantes e aplicação na máquina. |
| 1 · Texto e imagem | Concluído (20/12 · ADR 037) | Piloto multi-fonte (48 itens) + experimento completo Aula 5 em onboarding (`n=200` em 2 rodadas, `Kappa=1,00`; ablação temporal XGBoost `AUC 0,650→0,668`, `ΔAP +0,020` IC 95% > 0, `+13` perdas nos `981` por `R$ 0,48`). |
| 2 e 2B · Modelo e aulas | Recalculado (20/12 · ADR 036) | Oito saídas de experimentos refeitas + calibração Platt OOF (Brier 0,0955 < 0,0987) e grade de regularização (`regularizacao_xgb.csv`) integradas ao Bloco 7 do Notebook 18. |
| 3 e 3B · App | Atualizado (20/12 · ADR 036) | Sinais comportamentais TreeSHAP, retry com soma total de tokens, 8/8 exemplos vigentes aprovados, seletor Onda 2 (Indoor 15%), simulador What-If e log acumulado de revisões/custos. |
| 4 · Economia | Conferida em Excel (20/12) | Quatro abas com fórmulas recalculadas no Excel (incl. sensibilidade de A: 38 empate / 79 supera B). Conferir C18 a C22 de Piloto_Imediato e aprovar hipóteses das células laranja. |
| 5 · Conselho | Seis telas revisadas (20/12 · ADR 035 e ADR 036) | Data ajustada para Outubro/2026, 12 anuais alinhados na Opção A (Monitoramento na Onda 1), diálogo D001 atualizado; HTML e PDF regerados a partir de `src/conselho_v1.html`. |
| 6 · Diário e anexos | 8 seções atualizadas em 20/12 | Jornada D001 comportamental/calibrada, política de contato (Opção A nos 12 anuais), poder por ondas, sensibilidade de A e defesa do modelo com Platt e regularização. |
| 7 · Pacote | Recriado em 20/12 · 69 testes (`pytest` direto) | Conferir os passos do arquivo 00_LEIA-ME e testar o ZIP extraído em pasta limpa. |
| 8 · Revisão e submissão | Ações finais do grupo | Preencher avaliação humana (`avaliacao_mensagens.csv`), aprovar ADRs, revisar e aprovar PR `dev -> main`, testar o link público do Drive sem login e submeter na Adalove. |

## 4. Pontos que exigem a palavra do grupo

A recuperação dos registros de 24/11 e 26/11 saiu do escopo por orientação de Igor em 17/12. A comparação entre cortes permanece fundamentada nos dados do projeto.
- Validar a recomendação proposta na [ADR 030](../decisoes/030-piloto-retencao.md) e a consolidação na [ADR 033](../decisoes/033-fechamento-semana10-v1.md). Registrar a decisão coletiva e os revisores somente depois de ela ocorrer.
- No anexo C, o caso da carteira usa mensagem gerada por regras locais. A captura do Gemini usa um caso sintético. Para atender literalmente ao pedido de captura da API para um dos três casos da carteira, seria necessária autorização explícita para tratamento externo do briefing. Manter as identificações e a base fora de serviços externos.

## 5. Leitura de defesa

A subida do churn de 5,6% para 6,6% pede ação antes do desligamento. Em setembro, 705 de 866 pagantes com score a partir de 40% já desligaram a renovação. A proposta testa B em 1.963 elegíveis, com uma única mensagem revisada e sorteio por perfil. A onda 1 valida operação, custo e dano; só cerca de seis ondas somadas detectam 2 pontos. A escala é nova deliberação do Conselho. O ganho de 2 pontos não é resultado medido.

O efeito no grupo mensal ligado de agosto é exploratório. A janela de 51 dias e a nova comunicação diferem da onda futura. O aplicativo mede o risco de ficar sem acesso em 29/11 a partir do retrato de 30/09. O experimento de intervenção mede 60 dias desde o sorteio. Antes de qualquer ação real, atualizar os dados e confirmar permissões.

Para reproduzir a preparação, consultar [registro técnico 21](../notebooks/21_fechamento_semana10_v1.md). Para a auditoria anterior, consultar [registro 20](../notebooks/20_auditoria_pre_entrega_semana10.md).

A [ADR 034](../decisoes/034-narrativa-conselho-e-demo-gemini.md) registra a revisão narrativa e o novo atalho de demonstração. Para conferir a geração, seguir [o roteiro do Gemini](../saidas/semana10/04_Validar_Gemini.md).
