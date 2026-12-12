# Customer Segmentation Report — Semana 5

> Resumo executivo em linguagem de negócio (corte `30/09/2026`). Documento principal consolidado e apêndice técnico completo em [`resolucao_case_vitaliza_semana5.md`](resolucao_case_vitaliza_semana5.md).

## Quem são os 14.753 assinantes da Vitaliza

A Vitaliza encerrou setembro de 2026 com 14.753 assinantes pagantes ativos (R$ 405,6 mil/mês em receita mensal equivalente). A carteira é majoritariamente anual (57,5%) e concentrada em lojas de aplicativos (70,2% entre App Store e Google Play), com idade mediana de 47 anos e 8,6 meses de assinatura.

Agrupando os clientes exclusivamente pelo ritmo e pelo ambiente de treino nos últimos três meses — sem usar informação de cancelamento — emergem três segmentos claros e altamente estáveis: Atleta ao Ar Livre (47,0%), Praticante Indoor Regular (35,6%) e Hábito Fraco (17,4%).

| Segmento                  | Ativos   | Participação (%)   | Treinos/mês (mediana)   | Renovação desligada   | Receita mensal equiv. (R$)   |
|:--------------------------|:---------|:-------------------|:------------------------|:----------------------|:-----------------------------|
| Atleta ao Ar Livre        | 6.928    | 46,96              | 10,51                   | 340                   | 197.496,63                   |
| Praticante Indoor Regular | 5.253    | 35,61              | 9,78                    | 309                   | 150.747,05                   |
| Hábito Fraco              | 2.572    | 17,43              | 0,36                    | 1.606                 | 57.307,41                    |

![Quem são os 14.753 assinantes da Vitaliza](semana5_consolidada/personas.png)

## O que diferencia — e o que não diferencia — os três segmentos

Os segmentos refletem rotina e escolha de modalidade, não perfil demográfico ou canal de entrada. Modalidade principal, tipo de plano e status da renovação automática separam fortemente os três grupos.

Por outro lado, aquisição orgânica (~31%), uso de relógio conectado (~38%), pagamento via lojas (~70%), distribuição regional (~68% Sudeste) e idade (~47 anos) praticamente não mudam de um grupo para outro.

Atenção ao tempo de casa: no agregado, o Hábito Fraco parece mais antigo (10,8 meses) apenas por ser 95,2% composto por planos anuais que seguem ativos até o vencimento. Separando por plano, anuais empatam entre os três grupos (9,9 a 11,1 meses) e mensalistas do Hábito Fraco têm apenas 0,5 mês de casa.

| Segmento                  | Ativos   | Plano anual (%)   | Modalidade principal   | Renovação desligada (%)   |
|:--------------------------|:---------|:------------------|:-----------------------|:--------------------------|
| Atleta ao Ar Livre        | 6.928    | 50,04             | corrida (63.7%)        | 4,91                      |
| Praticante Indoor Regular | 5.253    | 48,79             | hiit (38.3%)           | 5,88                      |
| Hábito Fraco              | 2.572    | 95,18             | sem_treino (35.6%)     | 62,44                     |
| Base Total                | 14.753   | 57,47             | corrida (35.8%)        | 15,29                     |

![O que diferencia — e o que não diferencia — os três segmentos](semana5_consolidada/perfil_externo_segmentos.png)

## Perfis engajados: Atleta ao Ar Livre e Praticante Indoor Regular

1. Atleta ao Ar Livre (6.928 ativos · 47.0% · R$ 197.5 mil/mês): treina com alta frequência (10.5 treinos/mês; 92% das semanas ativas). com foco em corrida (corrida (63.7%)). caminhada e pedal. Divide-se meio a meio entre plano anual e mensal e tem baixa renovação desligada hoje (4.9%. 340 pessoas). Hipótese de saída: concluir uma prova ou meta pessoal reduz o valor percebido mesmo em quem treina muito. Ações — Produto: rotas GPS e metas progressivas pós-prova; Conteúdo: trilhas para o próximo desafio; Comunicação: celebrar marcos e sugerir nova meta; Retenção: testar continuidade de treino nos 340 com renovação desligada. sem desconto automático.

2. Praticante Indoor Regular (5.253 ativos · 35.6% · R$ 150.7 mil/mês): mantém a mesma disciplina semanal (9.8 treinos/mês; 92% das semanas ativas). mas em ambiente fechado (hiit (38.3%). força. funcional e yoga). Tem 48.8% no plano anual. 5.9% com renovação desligada (309 pessoas) e menor proporção de objetivos ligados a datas ou eventos (13.6%). Hipótese de saída: monotonia do catálogo ou dificuldade de encaixar sessões na semana corrida. Ações — Produto: séries indoor com progressão semanal; Conteúdo: novos blocos de força. mobilidade e treinos curtos de 15 minutos; Comunicação: curadoria focada na modalidade preferida; Retenção: testar seleção editorial nos 309 com renovação desligada.

| Segmento                  | Ativos   | Treinos/mês (mediana)   | Semanas com treino (%)   | Renovação desligada   |
|:--------------------------|:---------|:------------------------|:-------------------------|:----------------------|
| Atleta ao Ar Livre        | 6.928    | 10,51                   | 91,67                    | 340                   |
| Praticante Indoor Regular | 5.253    | 9,78                    | 91,67                    | 309                   |



## Hábito Fraco e a inversão de risco entre Maio e Julho

3. Hábito Fraco (2.572 ativos · 17.4% · R$ 57.3 mil/mês): baixa frequência (0.4 treino/mês) e concentra 100% dos 916 assinantes sem treino nos últimos três meses. É 95.2% anual. reúne 71% de todas as renovações desligadas da empresa (1.606 de 2.255) e tem a maior parcela de metas com prazo (25.2%). Ações — Produto: plano de retomada de baixa fricção (1–2 treinos/semana); Conteúdo: sessões rápidas de 10–15 minutos; Comunicação: separar mensalistas em formação de hábito. anuais com renovação desligada e anuais silenciosos antes de acionar contato.

Inversão de risco entre períodos: acompanhando clientes ativos com renovação ligada por 60 dias em dois cortes históricos, a liderança em taxa de saída muda conforme o mês. Em maio, o Atleta ao Ar Livre liderou em taxa (19,6%) e respondeu por 64,8% das saídas; em julho, o Hábito Fraco liderou em taxa (24,8%), mas o Atleta seguiu respondendo por 51,1% do volume total. Atuar só no grupo de maior taxa deixaria de fora mais da metade das perdas.

| Período   | Segmento                  | Base avaliada   | Saídas   | Taxa (%)   | Participação nas saídas (%)   |
|:----------|:--------------------------|:----------------|:---------|:-----------|:------------------------------|
| Mai/2026  | Atleta ao Ar Livre        | 6.498           | 1.272    | 19,58      | 64,77                         |
| Mai/2026  | Praticante Indoor Regular | 4.507           | 554      | 12,29      | 28,21                         |
| Mai/2026  | Hábito Fraco              | 958             | 138      | 14,41      | 7,03                          |
| Jul/2026  | Atleta ao Ar Livre        | 6.075           | 750      | 12,35      | 51,09                         |
| Jul/2026  | Praticante Indoor Regular | 4.547           | 454      | 9,98       | 30,93                         |
| Jul/2026  | Hábito Fraco              | 1.063           | 264      | 24,84      | 17,98                         |

![Hábito Fraco e a inversão de risco entre Maio e Julho](semana5_consolidada/coorte_60d.png)

## Mensal × Anual sob a mesma régua e lições da campanha de agosto

Comparar cancelamentos em 90 dias favorece artificialmente o plano anual, pois o contrato anual ainda não venceu nesse prazo. Usando três comparações justas com exposição equivalente, o quadro muda:

• Em 1 ano completo (incluindo os 10 dias de carência/reembolso do primeiro vencimento): o mensal perde 57,0% e o anual perde 35,6% — diferença real de 21,4 pontos percentuais. • Por vencimento em 2026: 45,1% dos contratos anuais que chegam à renovação não renovam, risco 4 vezes maior do que um ciclo mensal (10,9%). • Decisão de saída nos primeiros 90 dias (desligar renovação ou cancelar): 12,4% dos anuais já decidem sair cedo (contra 23,4% no mensal), criando perda silenciosa até o mês 12.

Campanha de agosto (14.120 clientes sorteados em 10/08): acompanhando cancelamentos nos 30 dias seguintes, nenhum envio (cupom 4,6%, desafio 5,2% ou conteúdo 6,1%) superou o grupo sem envio (5,5%) com segurança estatística. Não recomendamos escalar descontos automáticos antes de novos testes controlados.

| Critério de comparação                 | Plano   | Base avaliada   | Cancelamentos   | Taxa (%)   |
|:---------------------------------------|:--------|:----------------|:----------------|:-----------|
| Expiração em 1 ano (375d)              | mensal  | 11.249          | 6.413           | 57,01      |
| Expiração em 1 ano (375d)              | anual   | 8.067           | 2.873           | 35,61      |
| Perda por vencimento/ciclo (2026)      | mensal  | 55.411          | 6.028           | 10,88      |
| Perda por vencimento/ciclo (2026)      | anual   | 5.260           | 2.371           | 45,08      |
| Decisão de saída em 90d (opt-out/exp.) | mensal  | 17.554          | 4.105           | 23,38      |
| Decisão de saída em 90d (opt-out/exp.) | anual   | 11.870          | 1.468           | 12,37      |

![Mensal × Anual sob a mesma régua e lições da campanha de agosto](semana5_consolidada/comparacao_planos_justa.png)

## Prioridades imediatas, piloto de aprendizado e limitações

Ordem de ação recomendada na carteira atual: (1) diagnosticar os 2.255 assinantes que já desligaram a renovação (R$ 51,1 mil/mês; exatos R$ 51.065,27); (2) apoiar a formação de rotina dos 120 mensalistas em Hábito Fraco antes da próxima cobrança; (3) avaliar o risco de despertar cancelamentos nos 846 anuais silenciosos de Hábito Fraco antes de contatá-los; e (4) evoluir produto e conteúdo para os 11.532 praticantes regulares.

Piloto sugerido antes de escalar verba: sortear 400 clientes elegíveis com renovação desligada (200 recebem e-mail editorial sob medida e 200 permanecem como controle, custo direto de R$ 2, sem desconto, WhatsApp ou ligação ativa) e medir a continuidade em 60 dias. Na próxima etapa (Semana 10), entrará o modelo preditivo individual, o uso de IA generativa e o plano financeiro dentro do orçamento mensal de R$ 40 mil.

Limitações da análise (bloco único): (1) A pesquisa de saída cobre apenas 10,4% das saídas recentes e exclusivamente clientes Web, não representando os 70% que pagam via lojas de apps. (2) A ausência de treino no app ou relógio não distingue abandono de lesão, férias ou treino fora da plataforma. (3) As taxas históricas mostram comportamento de períodos passados e não são previsão individual nem comprovam efeito causal de preço ou campanha. (4) Assinantes com menos de 30 dias (1.119 pessoas) ainda têm histórico curto e recebem classificação inicial provisória. (5) Os dados detalhados de auditoria técnica, robustez dos grupos e reprodutibilidade constam no documento principal consolidado (saidas/resolucao_case_vitaliza_semana5.md).

| Prioridade operacional               | Assinantes   | Receita mensal equiv. (R$)   |
|:-------------------------------------|:-------------|:-----------------------------|
| 1 Diagnóstico da renovação desligada | 2.255        | 51.065,27                    |
| 2 Formação de hábito mensal          | 120          | 4.225,38                     |
| 3 Investigar antes de contato        | 846          | 18.345,62                    |
| 4 Monitorar continuidade             | 11.532       | 331.914,82                   |



## Referência técnica e rastreabilidade

- **Documento principal único (Negócios + Tecnologia):** [`resolucao_case_vitaliza_semana5.md`](resolucao_case_vitaliza_semana5.md)

- **Notebooks demonstrativos:** [`../notebooks/02_eda_e_hipoteses.ipynb`](../notebooks/02_eda_e_hipoteses.ipynb) e [`../notebooks/03_segmentacao_clusters.ipynb`](../notebooks/03_segmentacao_clusters.ipynb)

- **Tabelas agregadas:** `semana5_consolidada/tabelas/`