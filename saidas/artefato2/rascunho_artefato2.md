# Artefato 2 · Board Deck Vitaliza — rascunho de apoio

**Autora:** Lorena · **Data:** 24/11/2026 · **Status:** rascunho, a discutir com o grupo
**Deck (rascunho):** artifact "Vitaliza — Board Deck (Artefato 2, rascunho)" · **Planilha de ROI:** [`roi_board_deck.xlsx`](roi_board_deck.xlsx)

Atualizado em 08/12/2026 para a base completa do case (14.753 pagantes). Racional: [`notebooks/16_base_completa_artefato2.md`](../../notebooks/16_base_completa_artefato2.md). Pelo guia, a IA não decide segmento, threshold, caminho nem premissas do ROI: o que está marcado **[a preencher]** ou em laranja é do grupo.

## 1. O que falta e de quem depende

| Item obrigatório | Slide | Quem fornece | Situação |
|---|---|---|---|
| Confirmar com os professores o uso da base completa, e não dos números do guia | 1 | Grupo | A fazer |
| O que mudou desde o Artefato 1 | 2 | Grupo (24/11 e 01/12) | Sugestão no slide |
| Caminho, corte e marcos das semanas 4, 6 e 10 | 4 | Grupo | A decidir; evidência no slide |
| Frase de precisão ou recall (24/11) e corte antes e depois do César | 4 | Grupo | A fazer |
| Modelo final com a célula do notebook | 4 | Tecnologia | Há só o modelo de referência |
| Três clientes reais com score e decisão | 4 | Tecnologia + Negócios | A fazer |
| Mensagem gerada pelo app | 5 | Tecnologia | A fazer |
| Premissas laranja e custo de equipe | 5 | Grupo | A confirmar |
| Anexos A e B | Anexo | Grupo; rascunho abaixo | Parcial |

## 2. Planilha de ROI

- **Premissas:** azul = enunciado, guia ou medido na base; laranja = premissa a confirmar. Trocar o valor recalcula tudo.
- **ROI:** desafio para os mensalistas com renovação ligada, em três cenários que mudam só o efeito (limites e centro do intervalo de 95%).
- **Ação x público:** desafio contra cupom, efeito mínimo de cada canal e custo de acionar o anual parado.

## 3. Briefing da GenAI (rascunho para a Tecnologia)

| Campo | Conteúdo |
|---|---|
| Persona-alvo | Mensalista com renovação ligada (a confirmar pelo grupo) |
| Dados de entrada no prompt | segmento, score, [3 variáveis mais importantes do modelo], plano, tempo de casa, último treino |
| Objetivo da mensagem | Fazer o cliente voltar a treinar nos próximos 7 dias (não “impedir o cancelamento”) |
| Tom | Próximo, motivador, sem culpa; trata o cliente pelo nome |
| Formato | Push de até 120 caracteres ou e-mail de até 80 palavras, com um único convite à ação |
| Restrições | Não prometer desconto fora da oferta aprovada; não citar dados de saúde, idade, gênero ou localização; não mencionar o score; não contatar o anual que quase não treina |
| Teste | Grupo de controle sem mensagem, para medir uplift |

## 4. Riscos

Os quatro riscos do slide 6 já usam a base completa: efeito que não se repete (R$ 88 mil), anual parado acionado (R$ 37 mil por onda), custo fixo antes da prova (R$ 302 mil) e modelo que envelhece. Outros candidatos: Strava, LGPD e atraso dos dados.

## 5. Anexo A · Diário de decisões (rascunho a partir do histórico do repositório)

| Data | Decisão | Alternativas descartadas | Quem defendeu | Evidência que decidiu |
|---|---|---|---|---|
| 05/11/2026 | Segmentar só os 14.753 ativos (ADR 011) | Base inteira | [time] | Escopo do Artefato 1 |
| 11/11/2026 | Propor segmentação da base inteira (ADR 018/019) | Só ativos | Lorena | Segmentar só ativos esconde o mensalista sem hábito que sai antes do corte |
| 12/11/2026 | Consolidar em janela de 84 dias e avaliação em coortes (ADR 020) | Proposta de 11/11 | Igor | Revisão: métricas por pessoa-tempo e janela condicionada à saída |
| 12/11/2026 | Auditar o deck: receita de 12 meses, poder do piloto, orçamento em fases (ADR 024) | Manter números anteriores | Lorena | Feedback do time; piloto de 200 por grupo só detectava efeitos ≥ 6,9 p.p. |
| [24/11/2026] | [Frase de precisão ou recall do grupo] | [__] | [__] | [__] |
| [26/11/2026] | [Threshold calibrado com o César] | [__] | [__] | [__] |
| 08/12/2026 | Usar a base completa do case no Artefato 2 | Arquivo de 4.000 clientes e números do guia | Lorena | [razão do grupo] |
| [__] | [Caminho recomendado] | [__] | [__] | [__] |

## 6. Anexo B · Registro de uso de IA (entradas desta preparação)

| Data | Ferramenta | Para quê | O que a IA propôs (trecho) | O que o grupo fez e por quê |
|---|---|---|---|---|
| 11/11/2026 | Claude (Claude Code) | Segmentação e deck do Artefato 1 | k=3 com 5 variáveis de comportamento na base inteira | [Mantido como proposta; o time consolidou outra janela na ADR 020] |
| 12/11/2026 | Claude (Claude Code) | Auditoria dos números do deck | “A receita anual estava superestimada: R$ 4,7 mi em 12 meses, não R$ 5,2 mi” | [__] |
| 24/11/2026 | Claude (Claude Code) | Esqueleto do Board Deck, planilha de ROI, briefing e riscos | Estrutura dos 6 slides; tabela A × B com números do case v2; ROI em três cenários | [Preencher: o que foi mantido, mudado ou descartado] |
| 08/12/2026 | Claude (Claude Code) | Modelo de referência, efeito da campanha por grupo, planilha de ROI e textos dos 6 slides | “Opção 1: começar sem plataforma e liberar o resto da verba só se a próxima onda confirmar o efeito” | [Preencher: o que foi mantido, mudado ou descartado] |

Regra do guia: conferir toda conta e todo dado que a IA produzir. Número que não bate com o arquivo ou com o modelo do grupo conta como erro do grupo.
