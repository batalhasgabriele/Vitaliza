# Mini deck — versão consolidada

> Cinco slides. Abrir `semana5_consolidada/mini_deck.html`; tabelas completas no relatório.

---

## Três perfis para orientar produto e retenção

A Vitaliza tem 14.753 pagantes ativos; a segmentação parcimoniosa (ADR 027) separa frequência e ambiente de treino sem usar churn.

k = 3 é ótimo global (Silhueta 0,617; bootstrap ARI 0,999 em 50 reamostras; RobustScaler ARI 0,962).

Os segmentos definem frentes distintas de produto, conteúdo, comunicação e retenção.

| Perfil                    | Ativos   | Provisórios   | Sem treino (84d)   |
|:--------------------------|:---------|:--------------|:-------------------|
| Atleta ao Ar Livre        | 6.928    | 591           | 0                  |
| Praticante Indoor Regular | 5.253    | 410           | 0                  |
| Hábito Fraco              | 2.572    | 118           | 916                |

![Três perfis para orientar produto e retenção](semana5_consolidada/personas.png)

---

## Quem são as pessoas em cada segmento

Modalidade principal, plano, tempo de casa por plano e renovação desligada separam bem os grupos.

Aquisição orgânica (~31%) e uso de relógio (~38%) não diferenciam os segmentos.

Os 916 inativos na janela ficam concentrados no Hábito Fraco sem distorcer o perfil indoor.

| Perfil                    | Ativos   | pct_anual   | tempo_casa_meses_mediana   | pct_renovacao_desligada   |
|:--------------------------|:---------|:------------|:---------------------------|:--------------------------|
| Atleta ao Ar Livre        | 6.928    | 50,04       | 8,08                       | 4,91                      |
| Praticante Indoor Regular | 5.253    | 48,79       | 8,28                       | 5,88                      |
| Hábito Fraco              | 2.572    | 95,18       | 10,84                      | 62,44                     |
| Base Total                | 14.753   | 57,47       | 8,64                       | 15,29                     |

![Quem são as pessoas em cada segmento](semana5_consolidada/perfil_externo_segmentos.png)

---

## Risco inverte entre Maio e Julho; Atleta lidera volume

Em maio, Atleta ao Ar Livre liderou em taxa (19,6%) e volume (64,8% das saídas); em julho, Hábito Fraco liderou em taxa (24,8%), mas Atleta seguiu com 51,1% do volume.

Focar só na maior taxa deixaria de fora mais da metade das saídas; é preciso combinar formação de hábito e continuidade pós-meta.

| corte      | Perfil                    | Pessoas   | Saídas   | Taxa (%)   | Cobertura das saídas (%)   |
|:-----------|:--------------------------|:----------|:---------|:-----------|:---------------------------|
| 2026-05-31 | Atleta ao Ar Livre        | 6.498     | 1.272    | 19,58      | 64,77                      |
| 2026-05-31 | Praticante Indoor Regular | 4.507     | 554      | 12,29      | 28,21                      |
| 2026-05-31 | Hábito Fraco              | 958       | 138      | 14,41      | 7,03                       |
| 2026-07-31 | Atleta ao Ar Livre        | 6.075     | 750      | 12,35      | 51,09                      |
| 2026-07-31 | Praticante Indoor Regular | 4.547     | 454      | 9,98       | 30,93                      |
| 2026-07-31 | Hábito Fraco              | 1.063     | 264      | 24,84      | 17,98                      |

![Risco inverte entre Maio e Julho; Atleta lidera volume](semana5_consolidada/coorte_60d.png)

---

## Mensal × Anual exige mesma exposição contratual

Em 1 ano completo (375d), o mensal perde 57,0% vs. 35,6% no anual; mas no vencimento anual, 45,1% não renovam (4× o risco de um ciclo mensal).

Nos primeiros 90 dias, 12,4% dos anuais já desligam a renovação, acumulando perda silenciosa até o mês 12.

| rotulo                                 | Plano   | Taxa (%)   |
|:---------------------------------------|:--------|:-----------|
| Expiração em 1 ano (375d)              | mensal  | 57,01      |
| Expiração em 1 ano (375d)              | anual   | 35,61      |
| Perda por vencimento/ciclo (2026)      | mensal  | 10,88      |
| Perda por vencimento/ciclo (2026)      | anual   | 45,08      |
| Decisão de saída em 90d (opt-out/exp.) | mensal  | 23,38      |
| Decisão de saída em 90d (opt-out/exp.) | anual   | 12,37      |

![Mensal × Anual exige mesma exposição contratual](semana5_consolidada/comparacao_planos_justa.png)

---

## Priorizar diagnóstico, continuidade e testes controlados

Atuar primeiro nos 2.255 com renovação desligada e nos mensalistas em formação de hábito; campanha de agosto não provou ganho causal de cupom.

Piloto editorial proposto (200 × 200 e-mails, custo R$ 2) antes de escalar ofertas, WhatsApp, CS ou API na Semana 10.

| Prioridade operacional               | Clientes   | Receita equivalente (R$/mês)   |
|:-------------------------------------|:-----------|:-------------------------------|
| 1 Diagnóstico da renovação desligada | 2.255      | 51.065,27                      |
| 2 Formação de hábito mensal          | 120        | 4.225,38                       |
| 3 Investigar antes de contato        | 846        | 18.345,62                      |
| 4 Monitorar continuidade             | 11.532     | 331.914,82                     |

![Priorizar diagnóstico, continuidade e testes controlados](semana5_consolidada/prioridades.png)