# Customer Segmentation Report — Semana 5

> Versão consolidada autoritativa, ADR 020 + ADR 027. Corte: 30/09/2026. Gerado por src/consolidar_semana5.py.

## Retenção: segmentar, medir e testar

A Vitaliza encerrou setembro de 2026 com 14.753 assinantes pagantes ativos (57,5% no anual e 42,5% no mensal; 70,2% via lojas de apps). O churn mensal médio subiu de 5,68% em 2025 para 6,68% em jan–set/2026 (pico de 8,1% em abril, onde 1.158 perdas reconciliadas em Brasília equivalem a 8,13% vs. 8,11% no enunciado).

Modelo parcimonioso (ADR 027) sobre os 14.753 pagantes ativos na janela de 84 dias: frequência mensal (log1p, teto p99) e proporção de treinos ao ar livre (com imputação neutra pela média dos praticantes, 54,2%, para os 916 inativos na janela, evitando viés indoor). Regularidade (Spearman 0,884 com treinos/mês), intenção declarada (mediana 3 dias/sem em todos os grupos) e diversidade de modalidades foram mantidas como variáveis descritivas. Com k = 3, o modelo é ótimo global em Silhueta (0,617) e Davies-Bouldin (0,596), com bootstrap ARI 0,999 (n = 50).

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



## Risco por segmento (Maio × Julho) e comparação justa de planos

Inversão de risco entre coortes (Maio × Julho): entre pagantes com renovação ligada, a ordem da taxa de saída inverte conforme o período. Em maio, o Atleta ao Ar Livre liderou em taxa (19,6%) e concentrou 64,8% de todas as saídas, acima do Hábito Fraco (14,4%; 7,0% do volume) e do Praticante Indoor Regular (12,3%). Em julho, o Hábito Fraco passou a liderar em taxa (24,8%), mas o Atleta ao Ar Livre continuou respondendo por mais da metade do volume total de saídas (51,1%, com taxa de 12,4%). Conclusão estratégica: atuar apenas no segmento de maior taxa deixaria de fora 50% a 90% das novas saídas; a retenção exige duas frentes simultâneas — formação de hábito e diagnóstico no Hábito Fraco + continuidade pós-meta no Atleta ao Ar Livre.

Comparação justa Mensal × Anual sob mesma exposição contratual (removendo o viés da janela de 90 dias, na qual o anual ainda não vence): (1) Em 1 ano completo (375 dias, cobrindo o 1º vencimento anual), o mensal perde 57,0% e o anual perde 35,6% (diferença real de 21,4 p.p.). (2) Por evento de renovação programada em 2026, o risco concentrado no vencimento anual é 4× maior: 45,1% dos anuais não renovam no vencimento, contra 10,9% por ciclo mensal. (3) Olhando decisão de saída em 90 dias (opt-out ou expiração — acionável em ambos os planos), 12,4% dos anuais já desligam a renovação cedo (vs. 23,4% no mensal), acumulando perda silenciosa que só aparece no caixa no mês 12.

| corte      | Perfil                    | Pessoas   | Saídas   | Taxa (%)   | Cobertura das saídas (%)   |
|:-----------|:--------------------------|:----------|:---------|:-----------|:---------------------------|
| 2026-05-31 | Atleta ao Ar Livre        | 6.498     | 1.272    | 19,58      | 64,77                      |
| 2026-05-31 | Praticante Indoor Regular | 4.507     | 554      | 12,29      | 28,21                      |
| 2026-05-31 | Hábito Fraco              | 958       | 138      | 14,41      | 7,03                       |
| 2026-07-31 | Atleta ao Ar Livre        | 6.075     | 750      | 12,35      | 51,09                      |
| 2026-07-31 | Praticante Indoor Regular | 4.547     | 454      | 9,98       | 30,93                      |
| 2026-07-31 | Hábito Fraco              | 1.063     | 264      | 24,84      | 17,98                      |

![Risco por segmento (Maio × Julho) e comparação justa de planos](semana5_consolidada/coorte_60d.png)

## Mensal × Anual sob mesma exposição contratual

Comparação justa Mensal × Anual sob mesma exposição contratual (removendo o viés da janela de 90 dias, na qual o anual ainda não vence): (1) Em 1 ano completo (375 dias, cobrindo o 1º vencimento anual), o mensal perde 57,0% e o anual perde 35,6% (diferença real de 21,4 p.p.). (2) Por evento de renovação programada em 2026, o risco concentrado no vencimento anual é 4× maior: 45,1% dos anuais não renovam no vencimento, contra 10,9% por ciclo mensal. (3) Olhando decisão de saída em 90 dias (opt-out ou expiração — acionável em ambos os planos), 12,4% dos anuais já desligam a renovação cedo (vs. 23,4% no mensal), acumulando perda silenciosa que só aparece no caixa no mês 12.

| rotulo                                 | Plano   | denominador   | Expirações   | Taxa (%)   | IC95 inferior   | IC95 superior   |
|:---------------------------------------|:--------|:--------------|:-------------|:-----------|:----------------|:----------------|
| Expiração em 1 ano (375d)              | mensal  | 11.249,00     | 6.413        | 57,01      | 56,09           | 57,92           |
| Expiração em 1 ano (375d)              | anual   | 8.067,00      | 2.873        | 35,61      | 34,58           | 36,67           |
| Perda por vencimento/ciclo (2026)      | mensal  | 55.411,00     | 6.028        | 10,88      | 10,62           | 11,14           |
| Perda por vencimento/ciclo (2026)      | anual   | 5.260,00      | 2.371        | 45,08      | 43,74           | 46,42           |
| Decisão de saída em 90d (opt-out/exp.) | mensal  | 17.554,00     | 4.105        | 23,38      | 22,76           | 24,02           |
| Decisão de saída em 90d (opt-out/exp.) | anual   | 11.870,00     | 1.468        | 12,37      | 11,79           | 12,97           |

![Mensal × Anual sob mesma exposição contratual](semana5_consolidada/comparacao_planos_justa.png)

## Campanha de agosto (experimento A/B)

Campanha primária (10/08, expiração em 30 dias completos, todos os sorteados): nenhum braço apresentou diferença estatisticamente significativa frente ao controle após ajuste de múltiplas comparações. Isso impede atribuir ganho causal ao cupom sem novos testes controlados.

| Braço    | Pessoas   | Expirações   | Taxa (%)   | Diferença (p.p.)   | IC95 inferior   | IC95 superior   | p ajustado   |
|:---------|:----------|:-------------|:-----------|:-------------------|:----------------|:----------------|:-------------|
| controle | 3.579     | 196          | 5,48       | 0,00               | 0,00            | 0,00            | —            |
| cupom    | 3.472     | 161          | 4,64       | -0,84              | -1,86           | 0,18            | 0,32         |
| desafio  | 3.515     | 182          | 5,18       | -0,30              | -1,34           | 0,75            | 1,00         |
| conteudo | 3.554     | 218          | 6,13       | 0,66               | -0,43           | 1,74            | 0,71         |

![Campanha de agosto (experimento A/B)](semana5_consolidada/campanha.png)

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

| Perfil                    | Ativos   | pct_carteira   | pct_anual   | pct_mensal   | pct_loja_app   | pct_aquisicao_organica   | pct_usa_relogio   | tempo_casa_meses_mediana   | tempo_casa_anual_mediana   | tempo_casa_mensal_mediana   | idade_mediana   | regiao_top      | objetivo_top          | pct_objetivo_com_prazo   | modalidade_top     | pct_sem_treino_janela   | pct_renovacao_desligada   |
|:--------------------------|:---------|:---------------|:------------|:-------------|:---------------|:-------------------------|:------------------|:---------------------------|:---------------------------|:----------------------------|:----------------|:----------------|:----------------------|:-------------------------|:-------------------|:------------------------|:--------------------------|
| Atleta ao Ar Livre        | 6.928    | 46,96          | 50,04       | 49,96        | 70,68          | 31,34                    | 38,15             | 8,08                       | 9,92                       | 6,54                        | 46,80           | Sudeste (67.3%) | nao_informado (32.2%) | 17,96                    | corrida (63.7%)    | 0,00                    | 4,91                      |
| Praticante Indoor Regular | 5.253    | 35,61          | 48,79       | 51,21        | 70,06          | 31,52                    | 38,02             | 8,28                       | 10,55                      | 7,00                        | 47,30           | Sudeste (68.5%) | nao_informado (34.0%) | 13,65                    | hiit (38.3%)       | 0,00                    | 5,88                      |
| Hábito Fraco              | 2.572    | 17,43          | 95,18       | 4,82         | 69,28          | 31,38                    | 38,69             | 10,84                      | 11,10                      | 0,48                        | 47,00           | Sudeste (67.0%) | nao_informado (33.0%) | 25,23                    | sem_treino (35.6%) | 35,61                   | 62,44                     |
| Base Total                | 14.753   | 100,00         | 57,47       | 42,53        | 70,22          | 31,41                    | 38,20             | 8,64                       | 10,64                      | 6,64                        | 47,00           | Sudeste (67.7%) | nao_informado (33.0%) | 17,69                    | corrida (35.8%)    | 6,21                    | 15,29                     |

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