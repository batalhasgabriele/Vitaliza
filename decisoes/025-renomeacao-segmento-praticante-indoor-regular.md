# ADR 025: Renomeação do Segmento "Treino em Casa Guiado" para "Praticante Indoor Regular"

- **Data:** 12/12/2026
- **Autor(a) / Responsável:** Gabriele Batalha / Antigravity AI
- **Branch / Worktree:** `dev`
- **Status:** Aprovada / Implementada

---

## 1. Contexto e Motivação
Na avaliação da entrega parcial da Semana 5 ([Feedback_Semana5_Tech.md](../instrucoes-case/Feedback_Semana5_Tech.md), critério **3.4 Caracterização dos segmentos e contextualização com o negócio**), o professor de Tecnologia apontou que o rótulo **"Treino em Casa Guiado"** não tem sustentação empírica nos dados: o modelo K-Means separa esse grupo pela alta frequência/regularidade combinada à baixa proporção de treinos ao ar livre (modalidades indoor como força, funcional, HIIT e yoga), mas os dados não provam consumo de vídeos ou treinos guiados. Manter o termo "Guiado" induz o leitor executivo a uma conclusão não demonstrada.

## 2. Decisão Adotada
1. Substituir o rótulo **"Treino em Casa Guiado"** por **"Praticante Indoor Regular"** em todo o código vigente (`src/consolidar_semana5.py`, `src/personas_k3_deck.py`), tabelas derivadas, gráficos, relatórios executivos, mini deck, templates e guias da entrega.
2. Ajustar a descrição operacional do segmento para refletir estritamente o comportamento observado nos dados: treinos registrados predominantemente em ambiente fechado, com alta frequência e regularidade.
3. Preservar sem alteração retroativa os registros estritamente históricos (`decisoes/019-personas-k3-deck-executivo.md`, `saidas/historico_antes_adr020/` e `instrucoes-case/Feedback_Semana5_Tech.md`), mantendo a rastreabilidade da evolução do projeto.

## 3. Consequências e Impacto no Case
- **Rigor conceitual:** elimina a inferência indevida de "orientação guiada" no nome da persona, alinhando o rótulo diretamente às variáveis observáveis do K-Means.
- **Consistência cruzada:** todas as saídas consolidadas em `saidas/semana5_consolidada/`, relatórios em `saidas/` e documentação em `docs/` passam a usar **Praticante Indoor Regular** de forma unificada.
- **Nenhuma alteração numérica:** as fronteiras dos clusters, contagens (6.797 / 5.109 / 2.847) e métricas de desempenho permanecem idênticas.
