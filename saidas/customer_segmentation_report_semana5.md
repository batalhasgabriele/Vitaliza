# Customer Segmentation Report — Semana 5

> Versão consolidada autoritativa, ADR 020 + ADR 027. Corte: 30/09/2026. Gerado por src/consolidar_semana5.py.

## Retenção: segmentar, medir e testar

A série mensal reconstruída observa médias de 5,68% em 2025 e 6,68% em jan–set/2026. Abril registra 1.158 perdas contra 1.154 no case; divergência preservada, ainda sem causa reconciliada. O aumento após o reajuste não demonstra efeito causal de preço.

Modelo parcimonioso (ADR 027) sobre os 14.753 pagantes ativos na janela de 84 dias: frequência mensal (log1p, p99) e proporção de treinos ao ar livre (com imputação neutra pela média dos praticantes para os 916 inativos na janela, evitando viés indoor). Regularidade (Spearman 0,884 com treinos/mês), intenção declarada (mediana 3 dias/sem em todos os grupos) e diversidade de modalidades foram mantidas como variáveis descritivas. Com k = 3, o modelo é ótimo global em Silhueta e Davies-Bouldin, com alta estabilidade em bootstrap (n = 50) e entre escalonadores.

| Perfil                    | Ativos   | Provisórios   | Sem treino (84d)   | Receita equivalente (R$/mês)   |
|:--------------------------|:---------|:--------------|:-------------------|:-------------------------------|
| Atleta ao Ar Livre        | 6.928    | 591           | 0                  | 197.496,63                     |
| Praticante Indoor Regular | 5.253    | 410           | 0                  | 150.747,05                     |
| Hábito Fraco              | 2.572    | 118           | 916                | 57.307,41                      |

![Retenção: segmentar, medir e testar](semana5_consolidada/personas.png)

## Atleta ao Ar Livre

Contexto: Rotina frequente e predominantemente ao ar livre (corrida, caminhada e pedal).

Conflito e limite: Hipótese de churn: concluir uma meta ou evento-alvo pode reduzir o valor percebido mesmo com treino frequente. Os registros atuais não comprovam esse motivo; a extração textual ainda requer validação humana.

Retrato externo (fora do K-Means): 50.0% no plano anual, tempo de casa mediano de 8.1 meses, modalidade principal corrida (63.7%), uso de relógio 38.1% e aquisição orgânica 31.3%.

Produto, conteúdo, comunicação e retenção: Produto: rotas GPS, desafios progressivos pós-meta e marcos de evolução. Conteúdo: trilhas de preparação para novas provas/distâncias. Comunicação: celebrar recordes e propor o próximo objetivo. Retenção: para elegíveis com renovação desligada, testar continuidade de treino versus controle, sem desconto automático.

| Ativos   | Treinos/mês (mediana)   | Semanas com treino (%)   | Renovação desligada   |
|:---------|:------------------------|:-------------------------|:----------------------|
| 6.928    | 10,51                   | 91,67                    | 340                   |



## Praticante Indoor Regular

Contexto: Treinos frequentes e regulares registrados predominantemente em ambiente fechado (força, funcional, HIIT e yoga).

Conflito e limite: Hipótese de churn: monotonia de catálogo ou dificuldade de encaixar a rotina pode reduzir a continuidade. A modalidade observada, sozinha, não comprova essas causas.

Retrato externo (fora do K-Means): 48.8% no plano anual, tempo de casa mediano de 8.3 meses, modalidade principal hiit (38.3%), uso de relógio 38.0% e aquisição orgânica 31.5%.

Produto, conteúdo, comunicação e retenção: Produto: recomendação de séries indoor e ciclos semanais de progressão de carga/intensidade. Conteúdo: novos blocos de força, mobilidade e treinos curtos para dias corridos. Comunicação: curadoria editorial focada na modalidade principal. Retenção: para elegíveis com queda de regularidade, testar seleção editorial versus controle.

| Ativos   | Treinos/mês (mediana)   | Semanas com treino (%)   | Renovação desligada   |
|:---------|:------------------------|:-------------------------|:----------------------|
| 5.253    | 9,78                    | 91,67                    | 309                   |



## Hábito Fraco

Contexto: Baixa frequência registrada ou ausência total de treino na janela de 84 dias (inclui todos os 916 inativos e concentra a maior parcela da renovação desligada e do plano anual).

Conflito e limite: Hipótese de churn: dificuldade em formar rotina reduz o valor percebido; nos anuais, a perda financeira fica adiada até a renovação. Ausência de registro não revela lesão, motivação ou treino fora do app.

Retrato externo (fora do K-Means): 95.2% no plano anual, tempo de casa mediano de 10.8 meses, modalidade principal sem_treino (35.6%), uso de relógio 38.7% e aquisição orgânica 31.4%.

Produto, conteúdo, comunicação e retenção: Produto: fluxo de retomada guiada com metas mínimas (1–2 treinos/semana) e check-in de barreira. Conteúdo: sessões curtas de baixa fricção (10–15 min). Comunicação: separar mensal em formação de hábito, renovação já desligada e anual silencioso antes de acionar contato. Retenção: testar rotina inicial entre elegíveis versus controle.

| Ativos   | Treinos/mês (mediana)   | Semanas com treino (%)   | Renovação desligada   |
|:---------|:------------------------|:-------------------------|:----------------------|
| 2.572    | 0,36                    | 8,33                     | 1.606                 |



## Evidência histórica e campanha

Maio ajusta transformações e K-Means; julho usa o modelo congelado antes de observar os 60 dias seguintes, até 29/09. População primária: ativos com renovação ligada no início. Saída composta: sem acesso ou renovação desligada no fim. As taxas são históricas, sob as campanhas que ocorreram no período, não risco individual atual nem efeito causal. Setembro tem seu próprio ajuste descritivo; não transferimos automaticamente as taxas de julho à carteira atual.

Campanha primária: todos os sorteados em 10/08, expiração no intervalo [10/08,09/09). ICs não simultâneos; p ajustado para três comparações. Não significância não comprova ausência de efeito. Sensibilidades por plano, 51 dias e saída composta constam nas tabelas e têm correção separada para múltiplas comparações.

| Perfil                    | Pessoas   | Saídas   | Taxa (%)   | IC95 inferior   | IC95 superior   | Cobertura das saídas (%)   |
|:--------------------------|:----------|:---------|:-----------|:----------------|:----------------|:---------------------------|
| Atleta ao Ar Livre        | 6.075     | 750      | 12,35      | 11,54           | 13,20           | 51,09                      |
| Praticante Indoor Regular | 4.547     | 454      | 9,98       | 9,15            | 10,89           | 30,93                      |
| Hábito Fraco              | 1.063     | 264      | 24,84      | 22,33           | 27,52           | 17,98                      |
| Base                      | 11.685    | 1.468    | 12,56      | 11,97           | 13,18           | 100,00                     |

![Evidência histórica e campanha](semana5_consolidada/coorte_60d.png)

## Prioridades, viabilidade e limites

Prioridades são regras operacionais, não classes causais de persuadíveis ou sleeping dogs. Verificar elegibilidade e preferências de contato; atendimento necessário não é negado.

Piloto proposto: até 400 elegíveis com renovação desligada, estratificados por plano e persona; 200 e-mails editoriais e 200 controles. Custo R$ 2; sem desconto, WhatsApp, CS proativo ou API. Desfecho: ativa com renovação ligada em 60 dias; retomada em 30 dias e reclamações são secundários. Não executado. Se faltarem elegíveis, reduzir os dois braços igualmente. Dimensionar amostra antes de expandir. Cenários financeiros são hipóteses, não ROI comprovado.

Pesquisa: 353 respondentes entre 3.389 saídas de junho–setembro (~10,4%); 641 respondentes totais incluem ativos. Motivos Web não representam lojas. Datas em textos não orientam ação até validação manual. Receita equivalente não é margem nem receita em risco.

Qualidade: silhueta 0.617; Davies-Bouldin 0.596; bootstrap (n = 50) com todo pré-processamento reajustado, ARI médio 0.999. RobustScaler ARI 0.962; MinMaxScaler ARI 0.948. Cortes com menos de 30 dias têm atribuição provisória.

| Prioridade operacional               | Clientes   | Receita equivalente (R$/mês)   |
|:-------------------------------------|:-----------|:-------------------------------|
| 1 Diagnóstico da renovação desligada | 2.255      | 51.065,27                      |
| 2 Formação de hábito mensal          | 120        | 4.225,38                       |
| 3 Investigar antes de contato        | 846        | 18.345,62                      |
| 4 Monitorar continuidade             | 11.532     | 331.914,82                     |



## Caracterização externa dos segmentos (variáveis fora do K-Means)

| Perfil                    | Ativos   | pct_carteira   | pct_anual   | pct_mensal   | pct_loja_app   | pct_aquisicao_organica   | pct_usa_relogio   | tempo_casa_meses_mediana   | idade_mediana   | regiao_top      | objetivo_top          | pct_objetivo_com_prazo   | modalidade_top     | pct_sem_treino_janela   | pct_renovacao_desligada   |
|:--------------------------|:---------|:---------------|:------------|:-------------|:---------------|:-------------------------|:------------------|:---------------------------|:----------------|:----------------|:----------------------|:-------------------------|:-------------------|:------------------------|:--------------------------|
| Atleta ao Ar Livre        | 6.928    | 46,96          | 50,04       | 49,96        | 70,68          | 31,34                    | 38,15             | 8,08                       | 46,80           | Sudeste (67.3%) | nao_informado (32.2%) | 17,96                    | corrida (63.7%)    | 0,00                    | 4,91                      |
| Praticante Indoor Regular | 5.253    | 35,61          | 48,79       | 51,21        | 70,06          | 31,52                    | 38,02             | 8,28                       | 47,30           | Sudeste (68.5%) | nao_informado (34.0%) | 13,65                    | hiit (38.3%)       | 0,00                    | 5,88                      |
| Hábito Fraco              | 2.572    | 17,43          | 95,18       | 4,82         | 69,28          | 31,38                    | 38,69             | 10,84                      | 47,00           | Sudeste (67.0%) | nao_informado (33.0%) | 25,23                    | sem_treino (35.6%) | 35,61                   | 62,44                     |
| Base Total                | 14.753   | 100,00         | 57,47       | 42,53        | 70,22          | 31,41                    | 38,20             | 8,64                       | 47,00           | Sudeste (67.7%) | nao_informado (33.0%) | 17,69                    | corrida (35.8%)    | 6,21                    | 15,29                     |

![Perfil externo dos segmentos](semana5_consolidada/perfil_externo_segmentos.png)

## Seleção de k e robustez

![Seleção de k](semana5_consolidada/selecao_k.png)

| teste                               | ari_medio   | ari_minimo   | silhueta   | davies_bouldin   | execucoes   |
|:------------------------------------|:------------|:-------------|:-----------|:-----------------|:------------|
| StandardScaler + log1p (referência) | 1,00        | 1,00         | 0,62       | 0,60             | 1           |
| RobustScaler + log1p                | 0,96        | 0,96         | 0,52       | 0,73             | 1           |
| MinMaxScaler + log1p                | 0,95        | 0,95         | 0,64       | 0,61             | 1           |
| StandardScaler sem log1p            | 0,51        | 0,51         | 0,48       | 0,74             | 1           |
| Múltiplas sementes (10 seeds)       | 1,00        | 1,00         | —          | —                | 10          |
| Bootstrap com refit completo (n=50) | 1,00        | 0,99         | —          | —                | 50          |

## Campanha primária

| Braço    | Pessoas   | Expirações   | Taxa (%)   | Diferença (p.p.)   | IC95 inferior   | IC95 superior   | p ajustado   |
|:---------|:----------|:-------------|:-----------|:-------------------|:----------------|:----------------|:-------------|
| controle | 3.579     | 196          | 5,48       | 0,00               | 0,00            | 0,00            | —            |
| cupom    | 3.472     | 161          | 4,64       | -0,84              | -1,86           | 0,18            | 0,32         |
| desafio  | 3.515     | 182          | 5,18       | -0,30              | -1,34           | 0,75            | 1,00         |
| conteudo | 3.554     | 218          | 6,13       | 0,66               | -0,43           | 1,74            | 0,71         |

## Cenários de contribuição — hipóteses, não previsão

| tratados   | controle   | horizonte_meses   | delta_retencao_assumido   | receita_liquida_mensal_assumida   | custo_servir_mensal   | custo_contato   | custo_oferta   | custo_api   | contribuicao_incremental   |
|:-----------|:-----------|:------------------|:--------------------------|:----------------------------------|:----------------------|:----------------|:---------------|:------------|:---------------------------|
| 200,00     | 200,00     | 3,00              | -0,02                     | 27,49                             | 4,20                  | 2,00            | 0,00           | 0,00        | -281,48                    |
| 200,00     | 200,00     | 3,00              | 0,00                      | 27,49                             | 4,20                  | 2,00            | 0,00           | 0,00        | -2,00                      |
| 200,00     | 200,00     | 3,00              | 0,02                      | 27,49                             | 4,20                  | 2,00            | 0,00           | 0,00        | 277,48                     |
| 200,00     | 200,00     | 3,00              | 0,05                      | 27,49                             | 4,20                  | 2,00            | 0,00           | 0,00        | 696,70                     |

Receita líquida mensal assumida R$ 27,49; custo de servir R$ 4,20; permanência incremental assumida de três meses. Não somar CAC evitado sem demonstrar redução real de aquisição. API e ofertas são zero porque este piloto é editorial. Uma expansão exige custo oficial de API e contabilização dos compromissos futuros.

## Rastreabilidade

Tabelas completas e QA em `semana5_consolidada/tabelas/`. Método e reprodução em `../notebooks/12_consolidacao_semana5.md`. Gráficos, modelos e números anteriores são históricos, não devem ser misturados com esta versão.