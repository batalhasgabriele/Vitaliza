# Resolução Mestre do Case Vitaliza — Semana 5

> **Documento principal único da entrega (Negócios + Tecnologia).** Corte oficial dos dados: `30/09/2026`. Consolidação metodológica: [ADR 020](../decisoes/020-consolidacao-temporal-semana5.md), [ADR 025](../decisoes/025-renomeacao-segmento-praticante-indoor-regular.md) e [ADR 027](../decisoes/027-populacao-segmentacao-84d-refinamento-etapa4.md). Os demais artefatos da entrega ([relatório executivo](semana5_consolidada/relatorio_executivo.pdf), [mini deck](semana5_consolidada/mini_deck.pdf), [resumo de segmentação](customer_segmentation_report_semana5.md), [EDA](eda_e_hipoteses_vitaliza.md) e [notebooks](../notebooks/)) derivam desta mesma base e apontam para este documento.

---

## Sumário Executivo: Quem são os Assinantes da Vitaliza

A Vitaliza encerrou `30/09/2026` com **64.948 contas cadastradas** (**63.989 pessoas distintas** após identificar `959` pares de e-mails duplicados pela regra `USR-008`, sem nenhum par com ambas as contas ativas) e **14.753 assinantes pagantes ativos**, gerando **R$ 436.442,35** de receita líquida mensal em setembro (e **R$ 405.551,09/mês** em receita mensal equivalente da carteira ativa). A maioria dos pagantes está no plano anual (**57,5%**) e paga via lojas de aplicativos (**70,2%**: App Store e Google Play).

Antes de discutir retenção, a análise responde quem são essas pessoas e como utilizam a plataforma. A segmentação comportamental não supervisionada — construída **sem usar nenhuma variável de cancelamento ou saída** — divide toda a carteira ativa em **três perfis claros e altamente estáveis**:

| Segmento | Ativos (% carteira) | Sem treino (84d) | Treinos/mês (mediana) | Plano anual | Renovação desligada | Receita equiv. (R$/mês) |
|:---|---:|---:|---:|---:|---:|---:|
| **Atleta ao Ar Livre** | **6.928** (47,0%) | 0 | 10,51 | 50,0% | 340 (4,9%) | R$ 197.496,63 |
| **Praticante Indoor Regular** | **5.253** (35,6%) | 0 | 9,78 | 48,8% | 309 (5,9%) | R$ 150.747,05 |
| **Hábito Fraco** | **2.572** (17,4%) | 916 (35,6%) | 0,36 | 95,2% | 1.606 (62,4%) | R$ 57.307,41 |
| **Carteira Ativa Total** | **14.753** (100,0%) | **916** (6,2%) | **8,88** | **57,5%** | **2.255** (15,3%) | **R$ 405.551,09** |

**Principais conclusões para a Vitaliza:**
1. **Os segmentos refletem rotina e modalidade, não perfil demográfico ou canal:** modalidade principal, plano e renovação desligada separam fortemente os grupos; canal de cobrança, aquisição orgânica, uso de relógio, região e idade praticamente não variam entre eles.
2. **Cada segmento demanda ações próprias de produto, conteúdo, comunicação e retenção:** rotas GPS e novos desafios pós-meta para o *Atleta ao Ar Livre*; progressão e curadoria de séries em ambiente fechado para o *Praticante Indoor Regular*; fluxo de retomada de baixa fricção e separação entre mensal e anual silencioso para o *Hábito Fraco*.
3. **Na leitura de churn, olhar só a maior taxa induz erro de priorização:** entre maio e julho de 2026, a liderança em taxa de saída inverteu (Atleta liderou em maio com `19,6%`; Hábito Fraco liderou em julho com `24,8%`), mas o **Atleta ao Ar Livre respondeu por mais da metade do volume total de saídas em ambos os períodos (`64,8%` em maio e `51,1%` em julho)**.
4. **Comparando Mensal × Anual sob a mesma régua contratual:** em 1 ano completo (`375` dias), o mensal perde `57,0%` contra `35,6%` no anual; porém, **no vencimento anual, `45,1%` não renovam** (`4×` o risco por ciclo mensal, `10,9%`), e `12,4%` dos anuais já desligam a renovação nos primeiros 90 dias.

### Atendimento ao Guia da Semana 5

| Área | Requisito do guia | Onde está respondido neste documento |
|:---|:---|:---|
| **Negócios** | 3–4 segmentos com cartões de persona (sem usar target) | Seções 3 e 4 (perfis externos + 3 cartões completos) |
| **Negócios** | Hipóteses de drivers de churn por segmento | Seção 4.2 (matriz de hipóteses, evidências e testes) |
| **Negócios** | Priorização preliminar (imediata vs. monitoramento) | Seção 6 (4 públicos mutuamente exclusivos + piloto) |
| **Negócios** | Visualizações vindas da EDA | Gráficos incorporados nas Seções 1, 2, 3, 4, 5 e 6 |
| **Negócios** | Limitações da análise | Seção 7.2 (bloco único consolidado de limitações) |
| **Tecnologia** | Código para carregar, limpar e visualizar | Seções 7.1 e 8 + pipeline `src/` + 36 testes `pytest` |
| **Tecnologia** | Padrões e correlações com churn e marcos de 2026 | Seção 5 (série mensal, maio × julho, planos, pesquisa e campanha) |
| **Tecnologia** | Sustentar empiricamente a segmentação | Seções 2 e 3 (EDA 84d, `p99+log1p`, `k=2..8` e robustez `n=50`) |
| **Tecnologia** | História analítica em mini deck | [mini_deck.pdf](semana5_consolidada/mini_deck.pdf) / [mini_deck.html](semana5_consolidada/mini_deck.html) (5 slides) |

---

## 1. Retrato da Carteira de Assinantes (`14.753` Pagantes Ativos)

Antes de comparar quem permanece com quem cancela, descrevemos a carteira ativa em `30/09/2026` reconstruída pelos eventos contratuais (excluindo `60` contas internas `@vitaliza.com.br` e plano cortesia):

- **Plano:** `57,5%` anual (`8.478`) e `42,5%` mensal (`6.275`).
- **Canal de cobrança:** `36,6%` App Store, `33,6%` Google Play (`70,2%` em lojas), `20,3%` Web Cartão e `9,5%` Web Pix Automático.
- **Canal de aquisição:** `31,4%` orgânico, `16,9%` influenciador, `16,4%` Meta Ads, `15,1%` indicação, `10,4%` Google Ads e `9,8%` parceria corporativa.
- **Relógio conectado:** `61,8%` sem relógio, `19,5%` Garmin e `18,7%` Apple Watch (`38,2%` sincronizam treinos por relógio).
- **Perfil demográfico e relacionamento:** `67,7%` no Sudeste (`15,4%` Sul, `8,8%` Nordeste, `8,2%` Centro-Oeste), idade mediana de `47,0` anos (IQR `39,8–55,2`; `897` ausentes/anômalos preservados como nulos) e tempo de casa mediano de `8,6` meses (IQR `4,0–18,2`).
- **Atividade na janela recente de 84 dias:** `93,8%` (`13.837`) registraram ao menos 1 treino e `6,2%` (`916`) não registraram treinos na janela.

![Retrato da carteira de pagantes ativos](semana5_consolidada/retrato_carteira_ativos.png)

---

## 2. Exploração das Variáveis Comportamentais (84 Dias) e Transformações

As cinco variáveis comportamentais candidatas foram exploradas na **mesma população (`14.753` ativos)** e na **mesma janela fixa de 84 dias** usada na segmentação (restringida à vigência paga de cada assinatura, somando treinos de app e relógios deduplicados):

| Variável candidata (84d) | Nulos | Zeros | Mediana | P99 | Máximo | Assimetria | Uso no K-Means (ADR 027) |
|:---|---:|---:|---:|---:|---:|---:|:---|
| `treinos_mes` | 0 | 916 | 8,88 | 30,80 | 91,31 | +1,28 | **Entra** (após `p99 + log1p`) |
| `pct_ar_livre` *(praticantes)* | 916 | 827 | 0,71 | 1,00 | 1,00 | −0,28 | **Entra** (imputação neutra `0,542` p/ inativos) |
| `regularidade` | 0 | 916 | 0,83 | 1,00 | 1,00 | −1,15 | Descritiva (Spearman `ρ = 0,884` c/ `treinos_mes`) |
| `n_modalidades_unif` *(HIIT+Func)* | 0 | 916 | 4,00 | 5,00 | 5,00 | −1,04 | Descritiva (acompanha volume de treinos) |
| `dias_semana_pretendidos` | 1.747 | 0 | 3,00 | 7,00 | 7,00 | +0,48 | Descritiva (mediana `3,0` em todos os segmentos) |

**Três achados da EDA que definiram o pré-processamento:**
1. **Redundância de frequência:** `treinos_mes` e `regularidade` têm correlação de Spearman **`ρ = 0,884`** (Pearson `r = 0,774`). Mantê-las juntas dava peso duplo à frequência e degradava a separação.
2. **Inativos ≠ Indoor:** há **`916` assinantes sem treino na janela** e **`827` praticantes 100% indoor** (`pct_ar_livre = 0%`). Preencher os `916` nulos com `0,0` empurrava inativos para o polo indoor.
3. **Cauda longa em `treinos_mes`:** a frequência bruta chega a `91,31` treinos/mês (`skew = +1,28`). O teto `p99` (ajustado somente no conjunto de treino `>= 30` dias) seguido de `log1p` comprime a cauda até `3,43`, evita que poucos extremos dominem o z-score e eleva a silhueta do agrupamento de `0,481` para `0,617`.

![Exploração das 5 variáveis candidatas do K-Means](semana5_consolidada/eda_variaveis_kmeans_84d.png)

![Justificativa visual de corte p99 e log1p](semana5_consolidada/transformacao_log1p_p99.png)

---

## 3. Segmentação Refinada (ADR 027), Seleção de `k` e Robustez

O grupo decidiu formalmente na [ADR 027](../decisoes/027-populacao-segmentacao-84d-refinamento-etapa4.md) manter a **população de pagantes ativos na janela fixa de 84 dias (Opção A)** — preservando o foco operacional na carteira acionável pelo CRM e a validação temporal sem vazamento (maio → julho) — e incorporar a bateria de robustez e o retrato externo completo da revisão interna. Assinantes com menos de 30 dias (`1.119`) não ajustam os parâmetros do modelo, mas recebem classificação provisória e permanecem nas contagens e desfechos.

### 3.1 Ablação de variáveis e escolha de `k = 3` (ótimo global)
Ao eliminar a redundância de `regularidade`, o ruído de `dias_semana_pretendidos` e o viés indoor sobre os `916` inativos (imputando `pct_ar_livre` dos inativos pela média neutra dos praticantes, `54,2%`), o modelo parcimonioso com **`log1p(treinos_mes)` + `pct_ar_livre`** tornou **`k = 3` o ótimo global em toda a faixa `k = 2..8`**:

- **`k = 3` (escolhido):** **Silhueta `0,617`** (maior de toda a faixa), **Davies-Bouldin `0,596`** (menor de toda a faixa), queda acentuada da inércia (`14.961 → 6.493`, `-56,6%`) e menor grupo com `18,0%` no ajuste (`17,4%` da carteira total). Concordância de **`ARI = 0,931`** com os grupos anteriores da ADR 020.
- **O que `k = 2` separa (`Silhueta 0,506`):** divide apenas Indoor (`38,0%`) vs. Ar Livre + Inativos misturados (`62,0%`), perdendo o segmento de baixo hábito.
- **O que `k = 5` separa (`Silhueta 0,492`):** apenas fragmenta os praticantes regulares em subfaixas de intensidade (ex.: Atleta intenso `14,1/mês` vs. moderado `6,5/mês`), reduzindo a coesão sem criar personas de negócio distintas.

![Seleção de k (2 a 8)](semana5_consolidada/selecao_k.png)

### 3.2 Bateria completa de robustez (`robustez_segmentacao.csv`)
| Teste de robustez | ARI médio | ARI mínimo | Silhueta |
|:---|---:|---:|---:|
| `StandardScaler + log1p` (referência) | `1,000` | `1,000` | `0,617` |
| `RobustScaler + log1p` | **`0,962`** | `0,962` | `0,520` |
| `MinMaxScaler + log1p` | **`0,948`** | `0,948` | `0,637` |
| `StandardScaler` sem `log1p` | `0,507` | `0,507` | `0,481` |
| Múltiplas sementes (`10` seeds) | **`1,000`** | `1,000` | — |
| Bootstrap com refit completo (`n = 50`) | **`0,9986`** | `0,9916` | — |

---

## 4. Quem são as Pessoas em Cada Segmento (Perfis Externos e Personas)

Cruzando os 3 segmentos com variáveis **externas ao K-Means** (`caracterizacao_externa_segmentos.csv` e `poder_discriminacao_variaveis_externas.csv`):
- **O que diferencia fortemente os grupos:** modalidade principal (`V de Cramér = 0,765`), renovação automática desligada (`V = 0,602`) e plano anual vs. mensal (`V = 0,351`).
- **O que diferencia moderadamente:** objetivo declarado no onboarding (`V = 0,168`) e objetivo com prazo/evento (`V = 0,104` — mais alto no Hábito Fraco, `25,2%`, e no Atleta, `18,0%`, vs. `13,6%` no Indoor).
- **O que NÃO diferencia os grupos:** canal de cobrança (`V = 0,039`; ~70% lojas), aquisição (`V = 0,028`; ~31% orgânica), macrorregião (`V = 0,011`; ~68% Sudeste), uso de relógio (`V = 0,005`; ~38%), idade (`Eta² = 0,0004`; ~47 anos) e tempo de casa dentro do mesmo plano (no agregado o Hábito Fraco parece mais antigo — `10,8` meses — por ser `95,2%` anual; ao separar por plano, anuais empatam em `9,9–11,1` meses e mensalistas do Hábito Fraco caem para `0,5` mês).

![Perfil externo dos segmentos](semana5_consolidada/perfil_externo_segmentos.png)

### 4.1 Cartões de Persona (Produto, Conteúdo, Comunicação e Retenção)

#### 1. Atleta ao Ar Livre — `6.928` ativos (`47,0%` da carteira · `R$ 197,5 mil/mês`)
- **Quem é:** praticante frequente e regular (`10,5` treinos/mês; `91,7%` das semanas com treino; `80,8%` ao ar livre; modalidade principal `corrida` em `63,7%`). Equilibrado entre plano anual (`50,0%`) e mensal (`50,0%`), com baixa taxa atual de renovação desligada (`4,9%`, `340` pessoas), mas **concentra mais da metade do volume total de saídas nas coortes históricas**.
- **Produto:** rotas GPS, desafios progressivos pós-meta e marcos de evolução de ritmo/distância.
- **Conteúdo:** trilhas de preparação para novas provas e ciclos de manutenção pós-evento.
- **Comunicação:** celebrar recordes e propor o próximo objetivo antes que a meta atual termine.
- **Retenção:** para os `340` com renovação desligada, testar continuidade de meta/planilha versus controle sem desconto automático.

#### 2. Praticante Indoor Regular — `5.253` ativos (`35,6%` da carteira · `R$ 150,7 mil/mês`)
- **Quem é:** rotina igualmente frequente e consistente (`9,8` treinos/mês; `91,7%` das semanas com treino), porém em ambiente fechado (`14,3%` ao ar livre; modalidade principal `hiit` em `38,3%`, além de força, funcional e yoga). Mix de `48,8%` anual e `51,2%` mensal, com `5,9%` de renovação desligada (`309` pessoas) e menor proporção de objetivos atrelados a evento/prazo (`13,6%`).
- **Produto:** recomendação de séries indoor e ciclos semanais de progressão de carga/intensidade.
- **Conteúdo:** renovação frequente de blocos de força, mobilidade e treinos curtos (`15–20 min`) para dias corridos.
- **Comunicação:** curadoria editorial alinhada à modalidade principal registrada.
- **Retenção:** monitorar queda de regularidade e testar curadoria de novas séries versus controle para os `309` com renovação desligada.

#### 3. Hábito Fraco — `2.572` ativos (`17,4%` da carteira · `R$ 57,3 mil/mês`)
- **Quem é:** baixa frequência ou inatividade total na janela de 84 dias (`0,36` treino/mês; `8,3%` das semanas; engloba **100% dos `916` inativos**). É `95,2%` anual (apenas `124` mensalistas ativos, com mediana de `0,5` mês de casa), apresenta a maior parcela de objetivos ligados a prazo/evento (`25,2%`) e **concentra `71,2%` de todas as renovações desligadas da carteira (`1.606` de `2.255`)**.
- **Produto:** fluxo de retomada guiada com meta mínima (`1–2` treinos/semana) e check-in de barreiras.
- **Conteúdo:** sessões curtas de baixíssima fricção (`10–15 min`) focadas em recomeço.
- **Comunicação:** segmentar estritamente três subgrupos — renovação já desligada (`1.606`), mensalistas em formação de hábito (`124`) e anuais silenciosos (avaliar risco de "não perturbe" antes de contatar).
- **Retenção:** testar rotina inicial guiada nos elegíveis versus controle, medindo retomada em 30 dias e continuidade em 60 dias.

### 4.2 Matriz de Hipóteses de Drivers de Churn por Segmento

| Segmento | Hipótese principal de driver de churn | Evidência atual | Lacuna / Como validar |
|:---|:---|:---|:---|
| **Atleta ao Ar Livre** | Conclusão de prova/meta ou sazonalidade climática reduz valor percebido mesmo com alto engajamento | Lidera volume de saídas em maio (`64,8%`) e julho (`51,1%`); `18,0%` citam prazo/evento | Extração textual de datas requer validação humana + teste controlado pós-meta |
| **Praticante Indoor Regular** | Monotonia do catálogo ou perda de encaixe na rotina diária | Menor taxa histórica nas duas coortes (`12,3%` maio; `10,0%` julho), mas ainda gera ~`29%` das saídas | Avaliar relação entre variedade de séries/catálogo e queda de regularidade |
| **Hábito Fraco** | Dificuldade em consolidar rotina nos primeiros 30–60 dias; no anual, perda financeira fica adiada até o mês 12 | `62,4%` já desligaram a renovação; `95,2%` anual; taxa de `24,8%` em julho | Ausência de log não distingue lesão de treino fora do app; validar com piloto de retomada |

---

## 5. Leitura de Churn, Inversão Maio × Julho, Planos e Campanha

### 5.1 Série mensal de 2025–2026 e cobertura da pesquisa de saída
A reconstrução por eventos mostra média de churn mensal de **`5,68%` em 2025** para **`6,68%` em jan–set/2026**, com pico em abril (`1.158` expirações sobre `14.237` ativos = `8,13%`). O aumento coincide com o reajuste de março (`R$ 34,90 → R$ 39,90`), mas a série temporal sozinha não isola causalidade de preço frente a sazonalidade e mix de vencimentos. Na pesquisa de saída iniciada em junho, **`353` de `3.389` saídas (`10,4%`) responderam — 100% no canal Web**, deixando de fora os `70,2%` que pagam pelas lojas.

![Série mensal de churn](churn_mensal_2025_2026.png)

![Cobertura da pesquisa de saída](ponto_cego_cancelamentos.png)

### 5.2 Inversão da ordem de risco entre Maio e Julho (validação temporal congelada)
Com o modelo ajustado em maio (`2026-05-31`) e aplicado congelado a julho (`2026-07-31`) sobre ativos com renovação ligada (desfecho: perda de acesso ou desligamento da renovação em 60 dias):
- **Coorte de Maio (`n = 11.963`):** **Atleta ao Ar Livre liderou em taxa (`19,58%`) e volume (`64,77%` das saídas)**, à frente de Hábito Fraco (`14,41%`; `7,03%` do volume) e Praticante Indoor Regular (`12,29%`; `28,21%`).
- **Coorte de Julho (`n = 11.685`):** **Hábito Fraco assumiu a liderança em taxa (`24,84%`; `17,98%` do volume)**, enquanto **Atleta ao Ar Livre seguiu concentrando mais da metade do volume total (`51,09%`, taxa `12,35%`)** e Praticante Indoor Regular registrou `9,98%` (`30,93%` do volume).
- **O que muda na priorização:** depender da taxa de uma única coorte levaria a concentrar esforços apenas em Hábito Fraco e ignorar `50%` a `90%` das novas saídas. A estratégia da Vitaliza precisa operar em **duas frentes** — hábito/diagnóstico + continuidade dos regulares — e avançar para escore individual na Semana 10.

![Inversão de risco entre Maio e Julho](semana5_consolidada/coorte_60d.png)

### 5.3 Comparação justa Mensal × Anual sob mesma exposição contratual
Comparar expiração em 90 dias distorce a realidade porque o plano anual não vence nesse prazo. Aplicando **três lentes comparáveis** (`comparacao_planos_justa.csv`):
1. **Mesmo horizonte de 1 ano completo (`375` dias, cobrindo o 1º vencimento anual):** Mensal perde **`57,0%`** (`6.413 / 11.249`) vs. Anual **`35,6%`** (`2.873 / 8.067`) — diferença real de `21,4 p.p.` *(os 10 dias extras após o dia 365 capturam `92` perdas daquele mesmo 1º vencimento — `57` falhas de pagamento após carência/retentativas e `35` reembolsos na janela de 7 dias, evitando subestimar o churn anual em `0,8 p.p.`, `34,8%` vs. `35,6%`)*.
2. **Por evento de vencimento/renovação programada (jan–set/2026):** no vencimento, o **Anual perde `45,1%`** (`2.371 / 5.260`), **4× acima** da perda por ciclo mensal (**`10,9%`**, `6.028 / 55.411`).
3. **Decisão de saída em até 90 dias (opt-out OU expiração — ambos elegíveis):** Mensal **`23,4%`** vs. Anual **`12,4%`**, revelando que **1 em cada 8 anuais já desliga a renovação nos primeiros 90 dias**, criando risco silencioso até o mês 12.

![Comparação justa Mensal x Anual](semana5_consolidada/comparacao_planos_justa.png)

### 5.4 Campanha de agosto (`10/08/2026`, `n = 14.120` sorteados)
Na análise por intenção de tratar em 30 dias completos (expiração entre `10/08` e `09/09`, com correção de Bonferroni para os três braços): Controle `5,48%`, Cupom `4,64%` (`-0,84 p.p.`, não significativo), Desafio `5,18%` (`-0,30 p.p.`) e Conteúdo `6,13%` (`+0,65 p.p.`). **Nenhum braço superou o controle com significância estatística**, o que impede atribuir efeito causal ao cupom ou escalar descontos antes de testar com segmentação e poder estatístico adequados na Semana 10.

![Resultado da campanha de agosto](semana5_consolidada/campanha.png)

---

## 6. Priorização Operacional e Piloto Preliminar

Os `14.753` pagantes ativos são organizados em **quatro frentes mutuamente exclusivos** (combinando perfil comportamental, plano e estado da renovação):
1. **Diagnóstico imediato da renovação desligada (`2.255` clientes · `R$ 51,1 mil/mês`, exatos `R$ 51.065,27`):** público que já sinalizou intenção de saída (`1.606` em Hábito Fraco, `340` em Atleta, `309` em Indoor).
2. **Formação de hábito no mensal (`120` mensalistas em Hábito Fraco com renovação ligada):** atuação preventiva de curto prazo antes do próximo vencimento.
3. **Investigar antes de acionar (`846` anuais em Hábito Fraco com renovação ligada):** avaliar risco de despertar cancelamento ("não perturbe") antes de enviar campanha proativa.
4. **Monitorar continuidade e evoluir produto (`11.532` regulares com renovação ligada):** ações de produto/conteúdo por modalidade e alerta precoce de queda de rotina.

**Piloto proposto (ainda não executado):** randomizar `400` elegíveis com renovação desligada (`200` e-mails editoriais × `200` controle, custo direto de `R$ 2,00`, sem desconto, WhatsApp, CS ou API), medindo continuidade ativa com renovação ligada em 60 dias. Na Semana 10, a política completa de canais, ofertas, custos de API GenAI e ROI respeitará os tetos operacionais (`1.500` WhatsApp, `300` CS e `R$ 40.000/mês`).

![Prioridades operacionais](semana5_consolidada/prioridades.png)

---

## 7. Engenharia de Dados, Qualidade e Limitações da Análise

### 7.1 Pipeline Medalhão e Fechamento das Auditorias
- **Arquitetura:** Bronze imutável (`dados/brutos/`), Prata limpa em Parquet (`dados/processados/prata/`) e Ouro analítico (`dados/processados/ouro/`), todos mantidos fora do Git ([ADR 002](../decisoes/002-governanca-seguranca-repositorio.md), [ADR 014](../decisoes/014-arquitetura-medalhao-dados.md) e [ADR 026](../decisoes/026-preservacao-historico-git-sem-filter-repo.md)).
- **Reconciliações fechadas:** receita líquida de set/2026 = **R$ 436.442,35** (`93` cobranças duplicadas no mesmo dia removidas); `1.241.461` atividades válidas (`9.383` pares app+relógio deduplicados após ajuste UTC-3 do Garmin; `376.930` rótulos em inglês padronizados).
- **Pendências encerradas na Etapa 2 (`auditoria_divergencias.json`):**
  - **`USR-008` (e-mails duplicados):** `959` pares (`1.918` contas; `64.948` contas cadastradas → **`63.989` pessoas distintas**) sinalizados com `flag_email_duplicado` e `id_pessoa_canonico` em `usuarios_limpo.parquet`; **`0` pares têm ambas as contas ativas em `30/09/2026`**, confirmando impacto nulo sobre os `14.753` ativos e a segmentação.
  - **`REC-021` (abril e renovação):** em abril, `1.160` expirações brutas UTC `− 3` (`31/03` BR) `+ 1` (`30/04` BR) = `1.158` (idêntico a `data_fim`, diferença de `4` casos = `0,028 p.p.`, `8,13%` vs. `8,11%`, ambos `8,1%`). Nas `5` divergências de renovação (`0,03%` dos ativos), **5 de 5 renovaram normalmente após o último desligamento** (`4` com toggles invertidos no mesmo dia), sem impacto em churn.
  - **`USO-005` (`uso_mensal`):** documentado que `uso_mensal` omite treinos de relógio (Garmin/Apple Health); todas as métricas de frequência e regularidade leem diretamente `atividades_limpas.parquet`.

### 7.2 Bloco Único de Limitações da Análise
1. **Natureza descritiva e ausência de causalidade:** a Semana 5 não estima escore individual de churn nem prova efeito causal de preço, campanha ou intervenção; o modelo preditivo supervisionado, a modelagem de uplift e o ROI completo pertencem à Semana 10.
2. **Cobertura parcial da pesquisa de saída:** apenas `10,4%` das saídas de jun–set responderam (`353 / 3.389`) e **100% são do canal Web**, não representando os `70,2%` que pagam via App Store e Google Play.
3. **Observabilidade limitada do comportamento:** ausência de treino registrado na janela (`916` pessoas) não diferencia abandono real de lesão, férias ou prática fora do aplicativo/relógio.
4. **Assinantes recentes (`< 30` dias):** `1.119` clientes tiveram janela curta de observação e receberam classificação provisória.
5. **Extração textual exploratória:** classificações de objetivo/prazo do onboarding baseiam-se em expressões regulares sem validação manual; a extração auditada com IA generativa ocorrerá na Semana 10.
6. **Regras de negócio aproximadas:** a deduplicação de cobranças por usuário/valor/dia aproxima o ciclo contábil; receitas equivalentes não representam margem nem caixa garantido.

---

## 8. Mapa de Artefatos e Reprodutibilidade

- **Artefatos executivos (linguagem de negócio):** [Relatório Executivo PDF (6 páginas)](semana5_consolidada/relatorio_executivo.pdf) · [Mini Deck PDF (5 slides)](semana5_consolidada/mini_deck.pdf) · [HTMLs autossuficientes](semana5_consolidada/) · [Resumo Markdown](customer_segmentation_report_semana5.md) · [Mini Deck Markdown](mini_deck_eda_semana5.md).
- **Notebooks analíticos:** [02_eda_e_hipoteses.ipynb](../notebooks/02_eda_e_hipoteses.ipynb) · [03_segmentacao_clusters.ipynb](../notebooks/03_segmentacao_clusters.ipynb) · [12_consolidacao_semana5.md](../notebooks/12_consolidacao_semana5.md).
- **Governança e registro:** [decisoes.md](../decisoes.md) (ADRs 001–027) · [registro_limpeza_tratamento_dados.md](../docs/registro_limpeza_tratamento_dados.md) · [qa_entrega_semana5.md](qa_entrega_semana5.md).
- **Reprodução completa (da raiz do repositório):**
  ```powershell
  uv run --with-requirements requirements.txt python src/executar_semana5.py
  .\.venv\Scripts\python.exe -m pytest -v
  ```
