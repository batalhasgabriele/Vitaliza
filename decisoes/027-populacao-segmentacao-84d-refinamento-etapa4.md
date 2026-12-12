# ADR 027: Manutenção da População de Pagantes Ativos em 84 Dias (Opção A) e Refinamento Técnico da Etapa 4

- **Data:** 12/12/2026
- **Autor(a) / Responsável:** Gabriele Batalha / Equipe
- **Branch / Worktree:** `dev`
- **Status:** Aprovada / Implementada

---

## 1. Contexto e Motivação
Na avaliação parcial da Semana 5 ([Feedback_Semana5_Tech.md](../instrucoes-case/Feedback_Semana5_Tech.md)), o professor apontou que:
1. A consolidação da [ADR 020](020-consolidacao-temporal-semana5.md) substituiu a proposta da base inteira ([ADR 018](018-segmentacao-base-inteira.md), de autoria da Lorena) sem registro de decisão coletiva e deixou de fora o teste de robustez por escalonador e o retrato externo completo das personas (**Critérios 1.1, 3.3 e 3.4**).
2. No modelo de 5 variáveis da ADR 020, `treinos_mes` e `regularidade` apresentavam forte redundância de frequência (Pearson `r = 0,774`, Spearman `ρ = 0,884`), `dias_semana_pretendidos` não diferenciava os grupos (mediana `3,0` em todos os segmentos) e os **`916` assinantes sem treino na janela (`6,21%`)** recebiam `pct_ar_livre = 0,0`, confundindo inatividade com preferência indoor.
3. O bootstrap tinha apenas `5` reamostragens, faltava o gráfico de seleção de `k` (`k = 2..8`) com explicação do que `k = 2` e `k = 5` separam, e faltava conectar cada segmento a ações de **produto, conteúdo e comunicação** além de retenção.

## 2. Decisão Adotada
1. **População mantida (Opção A):** manter a população de **pagantes ativos na janela fixa de 84 dias** (`14.753` ativos em `30/09/2026`; ajuste em `13.634` com `>= 30` dias observados; validação temporal maio → julho sem vazamento de futuro), preservando o foco operacional na carteira acionável pelo CRM e a validação temporal elogiada no critério 3.3.
2. **Modelo parcimonioso não supervisionado (sem churn):** após ablação controlada (`diagnostico_variaveis_kmeans.csv`), adotar as **2 variáveis ortogonais** que governam a estrutura real dos perfis:
   - `log1p(treinos_mes)` (com teto `p99` ajustado apenas no conjunto de treino);
   - `pct_ar_livre` com **imputação neutra pela média dos praticantes (`0,542`)** para os `916` inativos na janela (`n_treinos == 0`), evitando viés indoor e preservando todos os inativos no segmento **Hábito Fraco**.
   - `regularidade`, `n_modalidades_unif` (com `hiit` + `funcional` unificados) e `dias_semana_pretendidos` permanecem como **variáveis descritivas** de leitura dos perfis.
3. **Escolha de `k = 3` (ótimo global):** com o modelo parcimonioso, `k = 3` passa a ser o ótimo global em toda a faixa `k = 2..8` tanto em **Silhueta (`0,617`)** quanto em **Davies-Bouldin (`0,596`)**, com cotovelo nítido na inércia (`14.961 → 6.493`, queda de `-56,6%`). `k = 2` mistura inativos com praticantes ao ar livre (`sil = 0,506`) e `k = 5` apenas subdivide praticantes regulares por faixa de volume (`sil = 0,492`).
4. **Bateria completa de robustez incorporada:** bootstrap elevado de `5` para **`50` reamostragens** com refit completo (`ARI médio = 0,9986`, mínimo `0,9916`), `10` sementes distintas (`ARI = 1,000`), `RobustScaler` (`ARI = 0,962`), `MinMaxScaler` (`ARI = 0,948`) e comparação sem `log1p` (`ARI = 0,507`, demonstrando o papel de `log1p` na compressão da cauda longa). Concordância com o modelo anterior da ADR 020: `ARI = 0,931`.
5. **Caracterização externa e ações de negócio:** incorporar o retrato externo completo (`caracterizacao_externa_segmentos.csv`, `poder_discriminacao_variaveis_externas.csv` e `perfil_externo_segmentos.png`), explicitando **o que diferencia** (modalidade principal `V = 0,765`, renovação desligada `V = 0,602`, plano `V = 0,351`, objetivo `V = 0,168`) vs. **o que não diferencia** (canal de cobrança `V = 0,039`, aquisição `V = 0,028`, região `V = 0,011`, relógio `V = 0,005`, tempo de casa `Eta² = 0,002`, idade `Eta² = 0,0004`), e conectar cada segmento a decisões de **produto, conteúdo, comunicação e retenção**.

## 3. Consequências e Impacto no Case
- **Tamanhos atualizados em `30/09/2026` (`14.753` ativos):**
  - **Atleta ao Ar Livre:** `6.928` ativos (`47,0%`, `0` sem treino, mediana `10,51` treinos/mês, `50,0%` anual, `4,9%` renovação desligada).
  - **Praticante Indoor Regular:** `5.253` ativos (`35,6%`, `0` sem treino, mediana `9,78` treinos/mês, `48,8%` anual, `5,9%` renovação desligada).
  - **Hábito Fraco:** `2.572` ativos (`17,4%`, inclui todos os `916` sem treino, mediana `0,36` treinos/mês, `95,2%` anual, `62,4%` renovação desligada).
- **Novos artefatos analíticos gerados pelo pipeline (`src/consolidar_semana5.py`):** `diagnostico_variaveis_kmeans.csv`, `comparacao_k2_k3_k5.csv`, `robustez_segmentacao.csv`, `caracterizacao_externa_segmentos.csv`, `poder_discriminacao_variaveis_externas.csv`, `selecao_k.png` e `perfil_externo_segmentos.png`.
- **Reexecução futura:** caso a Etapa 2 (`USR-008`, 959 pares de e-mail duplicado) altere a camada Prata, basta reexecutar `python src/consolidar_semana5.py` para propagar automaticamente os números atualizados.
