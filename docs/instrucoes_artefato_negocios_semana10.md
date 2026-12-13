# Instruções do Professor de Negócios — Artefato da Semana 10

> **Referência:** Slides oficiais apresentados pelo professor de Negócios (*"Artefatos - Descritos formalmente"* e *"Os 6 conteúdos do Board Deck"*).  
> **Fase do Projeto:** Preparação do Artefato de Negócios da Semana 10 (o Artefato 1 da Semana 5 já foi entregue).

---

## 1. Visão Geral: Artefato 2 — Board Recommendation Deck: Plano de Inteligência de Retenção

- **Formato:** Deck executivo de **6 slides**.
- **Contexto da Simulação:** Apresentação que **Camila Ferraz** faria ao **Conselho de Administração da Vitaliza** em **14 de novembro**.
- **Tom e Linguagem:** O deck deve ser elaborado como se fosse apresentado a um Conselho de Administração real:
  - Linguagem executiva;
  - Tom objetivo;
  - Incertezas reconhecidas explicitamente;
  - Plano de ação com *milestones* claros.

### Escopo Obrigatório
O deck deve cobrir:
1. **Diagnóstico do churn**;
2. **Os principais segmentos de cancelamento** identificados ao longo do módulo, traduzidos em **linguagem de negócio**;
3. **Comparação estruturada entre os Caminhos A e B** nas dimensões de:
   - Impacto financeiro;
   - Prazo;
   - Risco;
   - Posicionamento competitivo frente ao Strava;
4. **Recomendação justificada** com plano de ação e *milestones* das **primeiras 10 semanas**;
5. **Análise de riscos e contingências**.

---

## 2. Os 6 Conteúdos do Board Deck

> *Cada slide responde uma pergunta do Conselho.*

| Slide | Título do Slide | Pergunta / Conteúdo-Chave a Responder |
| :---: | :--- | :--- |
| **1** | **Diagnóstico do problema** | • O que está acontecendo<br>• Por que precisamos olhar agora |
| **2** | **O que os dados nos dizem** *(sobre quem cancela)* | • Os segmentos identificados no módulo<br>• Traduzidos em linguagem de negócio |
| **3** | **As duas apostas** *(e o que cada uma entrega)* | • Caminho A × Caminho B<br>• Impacto financeiro<br>• Prazo<br>• Risco<br>• Posicionamento competitivo (frente ao Strava) |
| **4** | **A recomendação** | • Qual caminho escolhido<br>• Justificativa<br>• Plano de ação<br>• *Milestones* das primeiras 10 semanas |
| **5** | **Plano de ação e métricas** *(de acompanhamento)* | • Custo da intervenção<br>• Receita preservada<br>• Métricas de acompanhamento<br>• Ponto de reavaliação |
| **6** | **Riscos e contingências** | • O que pode dar errado<br>• Como vamos saber antes (sinais de alerta)<br>• Plano B explícito |

---

## 3. Pauta da Reunião do Conselho (As 3 Deliberações que Alimentam o Artefato 2)

> *Três deliberações. O resultado de cada uma alimenta o Artefato 2.*  
> **Regra de síntese:** *O Caminho recomendado ao Conselho emerge das 3 deliberações.*

| # | Tema da Deliberação | Pergunta Central | Racional / Critério de Decisão | Saída Direta no Artefato 2 |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **THRESHOLD** | *A partir de que score a Vitaliza intervém?* | **Decisão de portfólio:** o corte define quantos clientes recebem atenção, qual o custo semanal e qual o risco aceito. | *Threshold* escolhido pelo Conselho $\rightarrow$ **Slide 4** do Board Deck |
| **2** | **PERSONAS** | *O que fazer com cada persona identificada?* | Para cada uma das **5 personas** do dataset Vitaliza — **intervir agora**, **monitorar**, ou **deixar ir**. Score + contexto guiam a decisão. | Decisão A/B/C por persona $\rightarrow$ **Slide 2** do Board Deck |
| **3** | **CUSTO DA DECISÃO** | *Qual o custo de errar em cada direção?* | **Falso positivo** custa orçamento. **Falso negativo** custa cliente. O Conselho define qual erro é mais caro para a Vitaliza agora. | Posicionamento de risco $\rightarrow$ **Caminho A ou B** do Artefato 2 |

---

## 4. Recap da Aula de Tecnologia — Em Linguagem Executiva

> *Recap rápido · sem matemática · só o que importa para a decisão.*  
> **Uso no Artefato 2:** *Vocês vão usar esses três conceitos para defender o Artefato 2 — não para fazer matemática nova.*

| # | Conceito | Síntese Executiva | Como Ler para a Decisão |
| :---: | :--- | :--- | :--- |
| **1** | **Matriz de confusão** | *Tabela 2×2 que conta acertos e erros* | O modelo acertou ou errou? E quando errou, errou para que lado? **Falso positivo** (alarme falso) ou **falso negativo** (passou batido)? Isso muda tudo na decisão. |
| **2** | **Precision e Recall** | *Duas perguntas executivas* | • **Precision:** dos que o modelo disse que iam cancelar, quantos cancelaram mesmo?<br>• **Recall:** dos que cancelaram, quantos o modelo pegou?<br>Não dá para ter os dois no máximo — é **trade-off**. |
| **3** | **ROC-AUC e PR-AUC** | *Modelo bom em geral, ou só num corte?* | Um número entre **0.5 e 1.0** que diz se o modelo separa bem cancelador de não-cancelador. Quanto mais perto de **1.0**, melhor — **independentemente do threshold escolhido**. |

---

## 5. Checklist Rápido de Construção (Guia Prático)

- [ ] **Slide 1 (Diagnóstico):** Deixar claro o cenário atual do churn e a urgência de agir agora.
- [ ] **Slide 2 (Quem cancela):** Traduzir os segmentos/clusters da análise de dados para uma leitura executiva de negócio (sem jargão puramente técnico), incorporando a **decisão A/B/C por persona** (*intervir agora, monitorar ou deixar ir*).
- [ ] **Slide 3 (Caminho A × Caminho B):** Comparar as duas apostas de forma simétrica em **impacto financeiro, prazo, risco e posicionamento competitivo frente ao Strava**.
- [ ] **Slide 4 (Recomendação):** Defender explicitamente o caminho que emerge das 3 deliberações (incluindo o **threshold escolhido** e o posicionamento de risco frente a falsos positivos vs. falsos negativos), justificar com base nos trade-offs e detalhar os *milestones* das **10 primeiras semanas**.
- [ ] **Slide 5 (Plano de ação e métricas):** Apresentar **custo da intervenção**, **receita preservada**, **KPIs/métricas de acompanhamento** e **ponto de reavaliação**.
- [ ] **Slide 6 (Riscos e contingências):** Listar o que pode dar errado, os **indicadores antecedentes** ("como vamos saber antes") e um **Plano B explícito**, mantendo transparência sobre incertezas.
- [ ] **Revisão de Formato:** Garantir exatamente **6 slides**, tom objetivo de Conselho de Administração e coerência numérica com os dados do projeto.

---

## 6. Referência Histórica: Artefato 1 (Semana 5 — Entregue)

Para manter a rastreabilidade com o que foi construído na primeira etapa e citado nos slides do professor:

> **Artefato 1 — Customer Segmentation Analysis Report**  
> Uma análise de segmentação com pelo menos 3-4 clusters identificados e descritos, hipóteses sobre os drivers de churn por segmento, e uma primeira priorização de quais segmentos merecem intervenção imediata versus monitoramento.  
> O artefato deve incluir visualizações dos dados e uma seção explicitando as limitações da análise (ausência dos dados granulares do Mixpanel, impossibilidade de analisar série temporal de engajamento). Seria um artefato de segmentação descritiva.
