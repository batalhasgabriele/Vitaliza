# Mini deck — versão consolidada

> Cinco slides. Abrir `semana5_consolidada/mini_deck.html`; tabelas completas no relatório.

---

## Três perfis para orientar a retenção

A carteira tem 14.753 pagantes ativos; a segmentação parcimoniosa (ADR 027) usa frequência e proporção ao ar livre em 84 dias, sem churn.

Silhueta de 0,617 em k = 3 (ótimo global de k = 2 a 8), com alta estabilidade em bootstrap (n = 50) e entre escalonadores.

Os grupos descrevem comportamento e orientam produto, conteúdo, comunicação e retenção.

| Perfil                    | Ativos   | Provisórios   | Sem treino (84d)   |
|:--------------------------|:---------|:--------------|:-------------------|
| Atleta ao Ar Livre        | 6.928    | 591           | 0                  |
| Praticante Indoor Regular | 5.253    | 410           | 0                  |
| Hábito Fraco              | 2.572    | 118           | 916                |

![Três perfis para orientar a retenção](semana5_consolidada/personas.png)

---

## Quem são as pessoas em cada segmento

Modalidade principal, plano, tempo de casa e renovação desligada separam bem os grupos.

Aquisição orgânica (~31%) e uso de relógio (~38%) variam pouco entre segmentos.

Inativos na janela (916 pessoas) permanecem concentrados no Hábito Fraco sem viés indoor.

| Perfil                    | Ativos   | pct_anual   | tempo_casa_meses_mediana   | pct_renovacao_desligada   |
|:--------------------------|:---------|:------------|:---------------------------|:--------------------------|
| Atleta ao Ar Livre        | 6.928    | 50,04       | 8,08                       | 4,91                      |
| Praticante Indoor Regular | 5.253    | 48,79       | 8,28                       | 5,88                      |
| Hábito Fraco              | 2.572    | 95,18       | 10,84                      | 62,44                     |
| Base Total                | 14.753   | 57,47       | 8,64                       | 15,29                     |

![Quem são as pessoas em cada segmento](semana5_consolidada/perfil_externo_segmentos.png)

---

## Hábito fraco concentra maior taxa em julho, mas não todas as saídas

Julho foi projetado no modelo de maio; atributos anteriores aos 60 dias de acompanhamento.

O alvo inclui perda de acesso ou renovação desligada, entre quem renovava no início.

A leitura é histórica, sob as campanhas do período; não é previsão para setembro nem efeito causal.

| Perfil                    | Pessoas   | Taxa (%)   | Cobertura das saídas (%)   |
|:--------------------------|:----------|:-----------|:---------------------------|
| Atleta ao Ar Livre        | 6.075     | 12,35      | 51,09                      |
| Praticante Indoor Regular | 4.547     | 9,98       | 30,93                      |
| Hábito Fraco              | 1.063     | 24,84      | 17,98                      |
| Base                      | 11.685    | 12,56      | 100,00                     |

![Hábito fraco concentra maior taxa em julho, mas não todas as saídas](semana5_consolidada/coorte_60d.png)

---

## A campanha exige distinguir intenção e perda financeira

ITT: todos os sorteados, expiração em 30 dias; ICs individuais e p ajustado para três contrastes.

Os intervalos incluem zero; isso não comprova ausência de efeito ou equivalência.

Desfecho composto, planos e 51 dias são sensibilidades exploratórias, sem identificação de uplift individual.

| Braço    | Pessoas   | Taxa (%)   | Diferença (p.p.)   | p ajustado   |
|:---------|:----------|:-----------|:-------------------|:-------------|
| controle | 3.579     | 5,48       | 0,00               | —            |
| cupom    | 3.472     | 4,64       | -0,84              | 0,32         |
| desafio  | 3.515     | 5,18       | -0,30              | 1,00         |
| conteudo | 3.554     | 6,13       | 0,66               | 0,71         |

![A campanha exige distinguir intenção e perda financeira](semana5_consolidada/campanha.png)

---

## Priorizar diagnóstico e aprender antes de ampliar

Renovação desligada exige diagnóstico; mensal com hábito fraco pode receber teste de formação de rotina.

Piloto editorial proposto: 200 e-mails e 200 controles, custo R$ 2; não comprova pequenos efeitos.

Validar elegibilidade e danos; ampliar com efeito e economia sustentáveis. Cenários não são retorno observado.

| Prioridade operacional               | Clientes   | Receita equivalente (R$/mês)   |
|:-------------------------------------|:-----------|:-------------------------------|
| 1 Diagnóstico da renovação desligada | 2.255      | 51.065,27                      |
| 2 Formação de hábito mensal          | 120        | 4.225,38                       |
| 3 Investigar antes de contato        | 846        | 18.345,62                      |
| 4 Monitorar continuidade             | 11.532     | 331.914,82                     |

![Priorizar diagnóstico e aprender antes de ampliar](semana5_consolidada/prioridades.png)