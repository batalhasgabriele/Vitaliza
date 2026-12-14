# ADR 030 — Piloto de prevenção por push

- **Data** 13/12/2026
- **Autor(a) / Responsável** Codex a pedido de Igor
- **Branch / Worktree** dev
- **Status** Implementada no simulador. Campanha proposta, sem aprovação ou disparo.

## 1. Contexto e motivação

O risco médio previsto em julho supera o observado. Ordenar a fila é defensável, mas calcular receita multiplicando score por LTV confundiria perda com efeito evitável. A renovação desligada concentra risco e exige abordagem própria.

## 2. Decisão adotada

Na fotografia de 30/09, considerar apenas mensais com renovação ligada e score XGBoost ≥ 20%. Testar um push de conteúdo após verificar elegibilidade e consentimento. Sortear por perfil e medir diferença de acesso em D+60 por intenção de tratar. Manter controle sem o convite. Nenhuma pessoa recebe mais de um push na semana.

## 3. Alternativas consideradas

A 15% a fila soma 3.594 e a precisão histórica cai a 14%. A 25% a fila cai a 1.027, mas a cobertura cai de 53% para 34%. Escolhemos cobertura intermediária pelo baixo custo variável e pela possibilidade de fadiga. Cupom exige absorver o desconto de quem já ficaria. Não investir em extração generativa sem medir ganho e custo.

## 4. Consequências e revisão

Simular ganho de 2 p.p. por três meses adicionais. Só expandir com limite inferior de 95% acima do equilíbrio recalculado e sem deterioração de reclamações ou descadastros. Revalidar a ordenação quando houver gabarito. Acompanhar [notebook 18](../notebooks/18_semana10.ipynb) e a planilha em saidas/semana10. A planilha anterior de artefato2 é histórica.
