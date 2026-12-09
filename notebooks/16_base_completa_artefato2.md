# 16 — Artefato 2 na base completa: modelo, campanha e ROI

**Autora:** Lorena, com apoio de IA (Claude Code) · **Data:** 08/12/2026 · **Status:** rascunho para discussão do grupo
**Substitui** o notebook 15 como base do Board Deck. Decisão da Lorena: usar sempre a base completa do case (12 tabelas, 14.753 pagantes).

## Pergunta
Quem a Vitaliza deve acionar, com qual ação, e o retorno paga os R$ 600 mil?

## Como refazer (nesta ordem)
1. `python src/modelo_referencia_artefato2.py`
2. `python src/uplift_campanha_artefato2.py`
3. `python src/robustez_uplift_artefato2.py`
4. `python src/planilha_roi_artefato2.py` (precisa de `openpyxl`)

Tabelas agregadas em `saidas/artefato2/base_completa/`; planilha em `saidas/artefato2/roi_board_deck.xlsx`.

## Regras
- Alvo do modelo: perder o acesso em 60 dias. Treino em 31/03 e 31/05, teste em 31/07.
- Campanha: grupos definidos com dados até 09/08, antes do sorteio; todos os sorteados contam; desfecho em 30/09.
- "Fora" = perdeu o acesso ou desligou a renovação. p corrigido por Holm nas 36 comparações.

## Resultados
- Corte alto só acha quem já avisou: em 0,40, 83% dos alcançados já desligaram a renovação; em 0,20, 26%.
- Mensalista com renovação ligada: perda de acesso de 11,7% no controle, 7,6% com desafio e 5,7% com cupom.
- Quem já desligou a renovação não reagiu a nenhuma ação (94,8% fora no controle; 94,4% a 94,9% nas ações).
- Anual que quase não treina: 8,9% fora no controle; 26,1% a 28,8% com contato.
- Cupom não se paga ao custo do enunciado: precisaria evitar 16 saídas por 100 clientes e evitou 9 no melhor recorte.
- ROI realista: R$ 163 mil de margem em 12 meses contra R$ 456 mil de custo fixo do Caminho B.

## Limites
- No desfecho principal da campanha (vencimento em 30 dias, todos os clientes) nenhuma ação foi conclusiva. Os efeitos por grupo são exploratórios e vêm de uma única onda.
- Nenhuma cobrança do braço cupom aparece com desconto; o custo real do cupom é desconhecido.
- O modelo superestima o risco (13,5% previsto, 10,5% observado) e é só referência até existir o modelo da Tecnologia.
- Custo do Caminho B e os R$ 600 mil vêm do guia, escrito para outra escala de base (27.901 pagantes).
- Perda de efeito por onda, número de ondas, churn de quem foi retido e custo de IA são premissas a confirmar.
