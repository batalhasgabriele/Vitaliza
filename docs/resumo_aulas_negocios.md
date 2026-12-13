# Guia de Referência: Resumo das Aulas de Negócios (Módulo 2 — MBA Inteli)

> Atualizado em 06/12/2026: Aulas 6, 7, 8, 9 (Clínica do Board Deck), Glossário de Intervenção/GenAI e `Passo a passo · Board Deck Vitaliza (Artefato 2)v2.docx` incluídos. Nota: o arquivo `Negócio_M2_MBA_IA_Dados_Aula6.pdf` na pasta `materiais-aulas/` é uma cópia da Aula 5 de Tecnologia (`12/11/2026`); o conteúdo da Aula 6 de Negócios (*Da Predição à Ação*) consta nos arquivos `Aula7.pdf` (págs. 24–44) e `Aula8.pdf` (págs. 1–54). Números didáticos de academia ou do *case v2* das aulas não substituem os números oficiais do Data Room (`AGENTS.md` / `dados/brutos/`). Fonte vigente da entrega Semana 5: ADR 020 e `notebooks/12_consolidacao_semana5.md`.

## Aula 4 — Storytelling com dados: do segmento à persona
Fonte: `materiais-aulas/Negócio_M2_MBA_IA_Dados_Aula4.pdf`, 03/11/2026, Prof. Fábio Cássio-de-Souza.

Objetivos: distinguir persona arquetípica de persona empírica; validar quanto uma hipótese separa grupos e cobre as saídas; comunicar a decisão de forma defensável. Persona é saída da análise, não personagem inventado com foto, profissão ou preferências sem variável correspondente.

O exemplo de Roberto mostra que todo dado tem data: mudança de convênio/localização não pode receber automaticamente o risco observado em pessoas que já entraram nessas condições. Pequenos recortes (n=8 no exemplo) não sustentam conclusão. Documentar o que o cadastro não atualiza e levar a incerteza ao campo Limite.

Uma hipótese deve apresentar tamanho do público, taxa de saída de quem atende à regra, taxa do restante, diferença em pontos percentuais e cobertura do total de saídas. Separação e cobertura são distintas: regras combinadas podem separar mais e atingir menos pessoas. Os percentuais ilustrativos da aula não são transferíveis ao dataset Vitaliza.

O cartão combina seis campos: **Setup** (estado normal), **Conflito** (tensão nos dados), **Resolução** (aprendizado), **Evidência** (número e população), **Decisão** (gatilho, ação e hipótese a testar) e **Limite** (o que não se pode concluir). Nome descritivo do comportamento; idade/gênero podem descrever, mas não são gatilho de oferta. Toda hipótese de efeito permanece a testar, mesmo quando a associação é forte. A aula alerta para frequência medida durante o desfecho e informação de fim de contrato usada com vazamento.

Formatos sugeridos: mini deck analítico de **3–5 slides**, com gráfico no centro, para tecnologia/produto; um cartão por persona, legível rapidamente; relatório executivo de **4–6 páginas** para Conselho/Camila. São orientações de comunicação, complementares à liberdade de formato do guia.

Próximo passo da aula: matriz valor × risco — proteger alto valor/baixo risco; priorizar alto valor/alto risco; manter baixo valor/baixo risco; monitorar baixo valor/alto risco. A tarefa é completar 3–4 personas e associar indicador de valor ao churn. Persona vem antes da prioridade.

Aplicação na ADR 020: cartões agregados, cobertura de saídas por segmento em coorte passada, intervalos de confiança, população explícita e cinco slides. Receita equivalente não é receita em risco; esta exige horizonte e taxa adequados. Métricas históricas não identificam resposta causal ao contato.

> **Propósito deste Documento:** Consolidar os conceitos, frameworks estratégicos, aprendizados, critérios de decisão, playbooks práticos e alertas metodológicos apresentados nas **Aulas 1 a 9 da Trilha de Negócios** (Prof. Fábio Cássio-de-Souza e Profa. Natália Kloekner), incluindo o **Glossário de Design de Intervenção & GenAI** e o **Passo a Passo do Board Deck (Artefato 2)**.
>
> **Regra de Uso no Projeto:** Este material deve ser **consultado sempre que necessário** para fundamentar nossas análises, escolhas de segmentação, formulação de hipóteses e construção dos artefatos das Semanas 5 e 10. Ele funciona como **base conceitual e metodológica**, sem nos restringir — podemos (e devemos) ir além dele combinando-o com as 12 tabelas reais do *data room* da Vitaliza e técnicas avançadas de Ciência de Dados e IA Generativa.
>
> **Regra de Atualização Contínua (Documento Vivo):** **Este arquivo DEVE ser atualizado SEMPRE que um novo arquivo de aula de Negócios for adicionado na pasta [`materiais-aulas/`](../materiais-aulas/)** (assim como [`docs/resumo_aulas_tecnologia.md`](resumo_aulas_tecnologia.md) deve ser atualizado sempre que entrar uma nova aula de Tecnologia).

---

## 📌 Nota de Alinhamento: Dados Ilustrativos das Aulas vs. Data Room Oficial do Case
Nos slides das aulas de Negócios, alguns exemplos didáticos utilizam recortes ilustrativos (ex.: base de `n = 4.000` de academia/fitness com colunas em inglês como `Avg_class_frequency_total`, `Near_Location`, ou o cenário executivo de `27.901` assinantes).
* **Conceitos e Frameworks das Aulas:** 100% aplicáveis e obrigatórios (Sistema 1 vs. 2, Vieses, Caminho A vs. B, Sleeping Dogs, Hipóteses em 3 partes, Árvore MECE, 5 Critérios de Segmentação, Comportamento vs. Demografia, Storytelling Executivo, Separar vs. Cobrir, Arco de 6 Blocos e 5 Regras do Cartão de Persona, Matriz Valor × Risco, LGPD).
* **Números Oficiais da Entrega do Grupo:** Devem sempre vir das **12 tabelas do Data Room da Vitaliza** e do **Enunciado Oficial do Case** (`64.948` contas cadastradas, `14.753` pagantes ativos no corte de `30/09/2026`, churn subindo de `5,6%` em 2025 para `6,6%` em 2026).

---

## 🏛️ Aula 1 — Inteligência de Mercado, Tomada de Decisão e Engenharia de Contexto com IA

### 1. O Território do Módulo: Do Dado à Decisão
* **O verdadeiro gargalo:** *"O problema não é só ter ou não ter dados. O problema é o que acontece entre o dado existir e a decisão ser tomada."*
* **Três pilares conectados:**
  1. **Inteligência:** Não é dado bruto; é o ponto em que o dado ganha contexto suficiente para influenciar uma decisão real.
  2. **Modelagem Preditiva:** Predizer não é adivinhar. É usar comportamento observável para antecipar risco, oportunidade e prioridade de ação antes que o problema vire fato consumado.
  3. **Crescimento:** Retenção é crescimento (provado com números de *unit economics*: LTV, CAC, MRR e Payback).

### 2. Psicologia da Decisão Executiva e Vieses Cognitivos
* **Intuição + Dados são complementares (Daniel Kahneman):**
  * **Sistema 1 (Rápido, Automático, Intuitivo):** Responsável por 90–95% das decisões diárias. Funciona bem em contextos familiares, mas traz o risco do executivo que *"já sabe"* como o cliente se comporta e decide antes de olhar o dado.
  * **Sistema 2 (Lento, Deliberado, Analítico):** Exige esforço consciente para estruturar critérios, dados e evidências que reduzem o ruído.
  * **Regra de Ouro de Kahneman:** *Avaliação estruturada de critérios (dados/evidências) + intuição calibrada no final = melhor preditor de desempenho.*
* **As 4 Armadilhas dos Vieses na Decisão (McKinsey — *Biases in Decision-Making*):**
  1. **Ancoragem:** Decisões distorcidas pelo primeiro número disponível (ex.: *"O churn do ano passado foi X%, então este ano deve ser parecido"*).
  2. **Viés de Confirmação:** Buscar apenas dados que confirmam a crença prévia e ignorar variáveis contrárias (ex.: cada diretor da Vitaliza culpando uma causa diferente).
  3. **Groupthink (Pensamento de Grupo):** O consenso sufoca a análise crítica; a harmonia da reunião vira prioridade sobre a qualidade da decisão.
  4. **Excesso de Otimismo:** Subestimar riscos técnicos e superestimar prazos e taxas de conversão.
  * *Evidência:* Decisões com debate estruturado têm **2,3x mais chance de dar certo**.

### 3. O Dilema Executivo da Vitaliza (Visão C-Level e Stakeholders)
* **Múltiplos Olhares (Política de Decisão Real):** O mesmo dado pode ser usado para defender lados opostos conforme o interesse do stakeholder:
  * **Rita Fontes (CFO):** Foco em ROI, razão LTV/CAC (piso saudável $\ge 3,0$), impacto no fluxo de caixa e viabilidade da captação da Série B. Avessa a premissas não declaradas.
  * **Marcelo Tavares (Head de Produto):** Foco em personalização, falta de diferenciação da experiência (*"tratamos corredor de maratona e quem quer perder 5kg como a mesma pessoa"*) e ameaça competitiva do **Strava Premium** (que lançou camada preditiva de engajamento personalizado no Brasil).
  * **Patrícia Marques (Head de CS):** Foco operacional imediatista (*"estancar a sangria primeiro"*), capacidade da equipe e contas recuperáveis no curto prazo.
  * **Diego Almeida (CTO):** Foco em viabilidade técnica, integração de sistemas dispersos, tempo de engenharia de dados e custo de infraestrutura.
* **Caminho A vs. Caminho B (e por que nenhum isoladamente basta):**
  * **Caminho A — *Win-Back* Reativo ("O Bombeiro"):** Dispara oferta quando o usuário clica em "Cancelar". É rápido, mas tem um **ponto cego estrutural**: não enxerga quem cancela silenciosamente fora do app (lojas Apple/Google, falha de pagamento/chargeback).
  * **Caminho B — *Engagement Forecasting* ("O Detector de Fumaça"):** Score preditivo que detecta desengajamento semanas antes. É o novo **piso competitivo** frente ao Strava, mas traz o risco de acordar ***Sleeping Dogs*** (clientes inativos que pagam por inércia e cancelam ao receberem comunicação).

### 4. Os 3 Pilares dos Artefatos de Negócios e Boas Práticas
1. **Segmentação Estratégica:** Transformar clusters estatísticos em interpretação de negócio (nomear e qualificar com tamanho, churn rate e receita).
2. **Criação de Personas Baseadas em Dados:** *Persona de dados $\neq$ Persona de marketing.* Toda persona deve ter âncora em variáveis da EDA: **quem é $\cdot$ o que faz $\cdot$ por que sai $\cdot$ custo financeiro da perda**.
3. **Valor Estratégico:** Calcular o **Valor em Risco** ($\text{Churn Rate} \times \text{Receita Média}$) e priorizar por **Impacto $\times$ Acionabilidade**.
* **Erros Comuns a Evitar:**
  * ❌ Persona sem âncora em dados $\rightarrow$ ✅ Todo atributo deve ter variável correspondente na EDA.
  * ❌ Segmentos genéricos demais $\rightarrow$ ✅ Nomear com intenção estratégica (ex.: *"O Entusiasta Frustrado"*).
  * ❌ Ignorar o valor financeiro $\rightarrow$ ✅ Sempre incluir **receita em risco** no documento final.
  * ❌ Documento feito só para cientistas de dados $\rightarrow$ ✅ Linguagem e visual acessíveis para C-level e Produto.

### 5. IA Generativa como Parceiro Metodológico (Engenharia de Prompt vs. Contexto)
* *"IA sem método é o viés de confirmação com velocidade de processamento."* (O efeito "espelho caro").
* **Plausível $\neq$ Evidência:** A IA gera hipóteses plausíveis (Sistema 1) em segundos, mas só os dados reais testam e derrubam ou confirmam essas hipóteses (Sistema 2). *"O julgamento é seu. A geração é dela."*
* **Engenharia de Prompt vs. Engenharia de Contexto:**
  * *Prompt:* Sintaxe, tom e formato do pedido no chat.
  * *Contexto:* O que você sabe sobre o problema antes de abrir o chat (hipóteses, variáveis, objetivos de decisão e quem vai usar o output).
* **Framework CREATE para Prompts Executivos:**
  * **C — Character (Papel):** Especialidade exata que a IA deve assumir.
  * **R — Request (Pedido):** Ação específica e clara.
  * **E — Examples (Exemplos):** O que incluir e o que evitar no raciocínio.
  * **A — Additions (Ajustes):** Audiência (CFO, CS, CTO, Board), tom e restrições.
  * **T — Type of Output (Formato):** Tabela, memo, 3 bullets executivos, JSON tipado.
  * **E — Extras:** Dados concretos do case, benchmarks e exigência de declarar premissas explicitamente.

---

## 🔬 Aula 2 — Traduzindo Problemas de Negócio em Hipóteses Analíticas

### 1. A Anatomia de uma Hipótese Testável (As 3 Partes Obrigatórias)
Para sair do achismo (*HIPPO — Highest Paid Person's Opinion*, ex.: *"O preço está alto demais"*), toda hipótese do projeto precisa ter:
1. **Afirmação Causal:** Diz o que causa o quê e em que direção (*"X faz Y acontecer"*).
2. **Métrica:** Qual variável, coluna ou taxa específica do dataset vai medir isso (*"Medido por..."*).
3. **Critério de Refutação Pré-definido:** O resultado numérico ou comparativo que derruba a hipótese, definido **antes** de olhar os dados (*"Cai se..."*).
   * *Lição central:* Sem critério de refutação, a hipótese se ajusta a qualquer resultado (opinião com cara de análise).
   * *Ausência de dados também é informação:* Se a base não tem variação ou histórico para testar uma hipótese diretamente, registrar o que os dados **não permitem testar** é um achado analítico obrigatório.

### 2. Árvore MECE de Hipóteses de Churn (4 Galhos)
Os fatores de cancelamento devem ser organizados em **4 galhos mutuamente exclusivos e coletivamente exaustivos (MECE)**:
1. **Características de Entrada:** Quem entrou? (idade, perfil demográfico, localização/CEP, canal de aquisição, objetivos declarados no onboarding).
2. **Comportamento de Uso:** O que a pessoa faz no app? (frequência de treinos, desaceleração recente, duração, uso de funcionalidades, gastos extras).
3. **Ciclo de Vida e Contrato:** Há quanto tempo está na base (*lifetime/tenure*) e com qual vínculo contratual (mensal vs. anual, canal de pagamento, proximidade de renovação)?
4. **Comunidade e Social:** Está conectada a outras pessoas? (participação em desafios/grupos, indicação de amigos, interações no feed social, parcerias/convênios).
* **Exercício Crítico Obrigatório:** Para cada coluna analisada, sempre responder: **"O que essa coluna NÃO mede?"** (ex.: frequência zero não distingue lesão física de insatisfação com o app).

### 3. As 3 Grandes Armadilhas Analíticas
1. **Vazamento de Dados (*Data Leakage* — "Toda variável tem data"):**
   * Variáveis medidas após ou durante o próprio evento de saída (ex.: frequência do mês corrente zerada porque o usuário já cancelou no início do mês, ou *lifetime* calculado até a data do cancelamento sem ancorar num corte fixo).
   * *Regra:* Usar apenas variáveis que já existiam **antes** do período de previsão (até a data de corte `30/09/2026`).
2. **Sinal do Contrato Mascarado:**
   * Variáveis como "meses até o fim do contrato" valem sempre 1 no plano mensal. Não são sinais puros de engajamento, mas sim um reflexo mecânico da modalidade contratual. Devem ser interpretadas junto com o contrato.
3. **Confusão entre Correlação, Causalidade e Viés de Seleção (Endogeneidade):**
   * Exemplo clássico: *"Quem participa de desafios cancela menos (6,7% vs. 18,6%)"* ou *"Quem está no plano anual cancela menos"*.
   * *Pergunta de negócio:* O desafio/plano anual **causa** retenção, ou usuários que já são motivados **escolhem** o plano anual e entram em desafios (efeito de seleção)?
   * *Como separar seleção de efeito causal:* Através de experimentos controlados (sorteio / Teste A/B, como a campanha de `10/08/2026` da Vitaliza) ou controlando por variáveis de engajamento prévio.

### 4. Ética, Poder Preditivo e Conformidade com a LGPD
* **Entender $\neq$ Decidir:**
  * Uma variável demográfica como **idade** pode apresentar alto poder preditivo univariado (mesmo controlando por tempo de casa), pois captura indiretamente renda, rotina ou maturidade que não estão no arquivo.
  * Contudo, **prever não é autorizar ação**: usar idade para definir preços, negar descontos ou restringir suporte pode configurar discriminação ilícita ou abusiva (**LGPD, Art. 6º, IX — Princípio da Não Discriminação**).
  * Além disso, o titular tem direito à revisão de decisões tomadas unicamente com base em tratamento automatizado (**LGPD, Art. 20**).
* **Descarte de Variáveis Sem Sinal:** Variáveis sensíveis ou cadastrais com AUC próximo de `0,50` (como gênero e telefone) não têm poder preditivo além do acaso e devem ser descartadas por parcimônia e governança.

---

## 🎯 Aula 3 — Comportamento vs. Demografia: O Valor Estratégico da Segmentação

### 1. O Que a Média Esconde
* Olhar apenas para o churn médio da base esconde grupos com comportamentos diametralmente opostos (grupos que vão de quase 0% a mais de 75% de churn).
* **Segmentar é o primeiro passo de qualquer decisão:** A pergunta deixa de ser *"qual variável prevê churn?"* e passa a ser **"qual grupo de clientes exige qual ação?"**.

### 2. As Três Lentes para Olhar o Mesmo Cliente
Dois assinantes com **cadastro demográfico idêntico** (mesma idade, mesmo gênero, mesma região) frequentemente apresentam comportamentos e desfechos opostos. Por isso, avaliamos o cliente sob **3 lentes**:

| Lente | Pergunta Central | Exemplos de Variáveis | Características e Limitações |
| :--- | :--- | :--- | :--- |
| **1. Demografia** | *Quem é?* | Idade, gênero, região/CEP, parceria de entrada | Estável e disponível no Dia 1 (*onboarding*), mas **não diz o que a pessoa faz nem como agir**. Tem baixo ganho marginal quando já temos comportamento. |
| **2. Comportamento** | *O que faz?* | Tempo de casa (*lifetime*), frequência de treinos, participação em desafios/grupos, plano, gastos extras | Muda ao longo do tempo e leva semanas para se formar, mas **prevê muito mais o churn** e **onde está a alavanca de ação**. |
| **3. Necessidade (*Jobs-to-be-Done*)** | *Por que contratou? Que progresso busca?* | Textos livres de metas no onboarding, posts no feed, motivos em tickets de suporte | Não vem pronta em colunas numéricas tradicionais; **exige extração de texto/imagem** (onde entra a IA Generativa no nosso projeto!). |

* **Três motivos para NÃO segmentar/agir pela idade (ou demografia pura):**
  1. Não diz o que fazer (qual intervenção oferecer).
  2. Não muda com a ação da empresa (a Vitaliza não muda a idade de ninguém, mas pode mudar a frequência de treinos ou a participação em desafios).
  3. Risco legal e ético de discriminação (LGPD, Art. 6º, IX).
  * *Síntese:* **Use a demografia para entender e controlar a análise (ou no Dia 1). Use o comportamento e a necessidade para segmentar e agir.**

### 3. O Paradoxo do Início (*Cold Start Problem*)
* Grande parte do churn (especialmente no plano mensal) ocorre nos **primeiros 30 a 90 dias de casa**, justamente quando o histórico comportamental ainda está se formando.
* **Estratégia em Camadas Temporais para a Vitaliza:**
  * **Na Entrada (Dia 1 / Mês 1):** Usar vínculo contratual (mensal vs. anual), canal de aquisição (indicação, parceria, influenciador) e **necessidade declarada no onboarding** (extraída via IA).
  * **Nas Primeiras Semanas:** Monitorar a formação de hábito (primeiros treinos por semana e entrada em desafios/comunidade).
  * **Após o Estabelecimento:** Usar o histórico comportamental completo e tendências de desaceleração (recência e variação de frequência).

### 4. Os 5 Critérios de Utilidade de um Segmento
Para validar se um segmento construído pelo grupo é realmente útil para o negócio, ele deve passar no **Checklist dos 5 Critérios** (Kotler / Frameworks de Segmentação):
1. **Mensurável:** É possível medir com precisão o tamanho ($n$ e $\%$ da base), o churn e a receita em risco do grupo?
2. **Substancial:** O grupo é grande ou valioso o bastante para justificar o custo de criar uma ação dedicada?
3. **Diferenciável:** O grupo apresenta comportamento e taxa de saída claramente distintos dos demais segmentos?
4. **Acessível:** A empresa consegue alcançar esse grupo por um canal viável no momento certo (ex.: Push, E-mail, WhatsApp, CS)?
5. **Acionável:** Existe uma intervenção clara (oferta, desafio, conteúdo, pausa) capaz de alterar o comportamento e reter esse cliente?
   * *Regra prática:* **Um segmento que prevê, mas não permite agir (não é acionável), serve apenas para diagnóstico — não serve para campanha.**

### 5. Cardápio de Técnicas de Segmentação e Cuidados Metodológicos
* **Técnica 1 — Regras de Negócio / Cortes Cruzados (ex.: Matriz Tempo de Casa $\times$ Frequência / RFM adaptado):**
  * *Vantagem:* Transparente, fácil de explicar ao Board e imediata de operar no CRM.
  * *Cuidado:* Diferenciar **frequência média histórica** (vida toda) de **recência / frequência recente** (últimas semanas antes do corte). No caso da Vitaliza, temos logs com datas que permitem medir recência e desaceleração!
* **Técnica 2 — Clusterização Estatística (*K-Means* e algoritmos não supervisionados):**
  * *Vantagem:* Descobre agrupamentos naturais combinando múltiplas variáveis sem cortes arbitrários prévios (e **sem usar a variável target de churn** para formar os grupos).
  * *Cuidados críticos com o K-Means:*
    1. O algoritmo **sempre** entrega grupos, mesmo que a separação seja fraca (sempre avaliar métricas como *Silhouette Score* e interpretabilidade).
    2. **Colunas binárias (0/1) e diferenças de escala dominam a distância euclidiana** se não houver padronização adequada.
    3. **Quem dá nome e sentido de negócio ao cluster é o analista, não o algoritmo** (ex.: transformar centroides em personas como *"Sozinhos em Risco"*, *"Turma dos Desafios"*, *"Veteranos Fiéis"*).
* **Técnica 3 — Microsegmentação (Múltiplos Scores: Risco $\times$ Valor/LTV $\times$ Uplift):**
  * Ideal para a fase prescritiva (Semana 10), cruzando probabilidade do modelo preditivo, efeito incremental da campanha A/B e valor financeiro.
* **Técnica 4 — Embeddings (Representação Vetorial de Histórico/Texto/Imagem):**
  * Conecta-se à extração via IA Generativa para enriquecer o perfil do usuário com dados não estruturados.

### 6. Governança de Dados Comportamentais (LGPD e Ecossistema Digital)
Mesmo dados comportamentais exigem governança rigorosa:
* **Base Legal (LGPD, Art. 7º):** Todo tratamento de dados exige base legal clara (consentimento ou legítimo interesse aplicável).
* **Princípio da Finalidade (LGPD, Art. 6º, I):** Dado coletado estritamente para prestar o serviço (ex.: rota GPS do treino) exige transparência e adequação de finalidade para ser usado em campanhas comerciais.
* **Dependência de Terceiros (ex.: Apple ATT e Lojas de App):** Mudanças nas políticas da Apple/Google restringem rastreamento externo e ocultam a tela de cancelamento. Por isso, **dados primários (*first-party data*) de uso dentro do próprio app da Vitaliza** são o ativo mais seguro e resiliente da empresa.

---

## 📖 Aula 4 — Storytelling com Dados: Do Segmento à Persona (`03/11/2026` — Detalhamento Completo)

### 1. O Caso do "Cadastro Desatualizado" (O Cartão do Roberto)
* **Regra de Ouro:** *"Todo dado tem data. Cadastro descreve a entrada, não o momento da decisão."*
* No exemplo da plenária ("Roberto"), os atributos estáticos do cadastro (`Partner = 1`, `Near_Location = 1`) refletiam o momento da matrícula, mas mudaram ao longo da jornada (perdeu o convênio e passou a morar longe).
* **Lições Analíticas e de Governança:**
  1. **Condição de entrada $\neq$ efeito de mudança:** Saber que quem *entrou* sem convênio e morando longe cancela 47% não significa automaticamente que quem *perdeu* o convênio hoje passa a ter esse mesmo risco.
  2. **Amostra pequena não sustenta conclusão:** Recortes excessivamente granulares (ex.: $n = 8$) não têm validade estatística e devem ir para a zona **"A validar"**.
  3. **O que vai para o campo Limite da Persona:** Quando uma variável é fotografada apenas na entrada (como dados de *onboarding* ou canal de aquisição inicial) e o sistema não registra atualizações cadastrais contínuas, isso deve ser declarado explicitamente no campo **Limite** do cartão de persona.

### 2. Persona Arquetípica vs. Persona Construída com Dados
* *"Persona é a saída da análise, não a entrada."*
* Só uma das duas serve para o Conselho de Administração e para decisões de retenção:

| Dimensão | ❌ Persona Arquetípica (ex.: *"Mariana, 32 anos, gosta de yoga e brunch"*) | ✅ Persona Construída com Dados (ex.: *"O novato que não se conectou"*) |
| :--- | :--- | :--- |
| **Origem** | Imaginação / empatia subjetiva + foto de banco de imagens | Segmento validado empiricamente na base real |
| **Mensuração** | Sem tamanho mensurável na base | Tamanho exato ($n$ e $\%$ da base ativa) |
| **Refutabilidade** | Sem números que possam ser testados ou refutados | Taxa de churn do grupo vs. base e fatia do churn total coberta |
| **Utilidade** | Útil para *designers* de interface, **inútil para o Conselho** | Gera uma **decisão testável** (gatilho + ação + hipótese com grupo controle) |

* **A Evolução Histórica da Persona com Dados:**
  * **1999 (Alan Cooper):** Persona para orientar design de produto.
  * **2006 (Thomas Davenport):** Análise de dados como vantagem competitiva (*Competing on Analytics*).
  * **2015 (Cole Nussbaumer Knaflic):** *Storytelling with Data* — o *"e daí?"*: a embalagem visual e narrativa muda a decisão executiva (ex.: trocar uma tabela fria de médias por um gráfico direto mostrando que *"9 em cada 10 cancelamentos ocorrem em até 2 meses de casa"*).
  * **Hoje (IA Generativa):** O prompt monta a narrativa e personaliza a abordagem em escala, mas **o número e o rigor metodológico continuam sendo responsabilidade do analista**.

### 3. Validação da Hipótese da Persona: Separar $\neq$ Cobrir
Ao validar a regra ou hipótese que define um segmento/persona, é obrigatório medir **duas dimensões complementares**:
1. **Poder de Separação (Diferença em pontos percentuais — pp):**
   * Compara a taxa de churn de **quem bate no critério** contra a taxa de churn de **quem não bate** ($\Delta = \text{Churn}_{\text{bate}} - \text{Churn}_{\text{não bate}}$).
2. **Cobertura do Churn (% do Churn Total):**
   * Mede qual fração de **todos os cancelamentos da empresa** está concentrada dentro daquele grupo ($\text{Cancelamentos no grupo} / \text{Total de cancelamentos da base}$).
* **Trade-off Fundamental:**
  * **Hipóteses combinadas** (ex.: $\le 2\text{ meses} + \text{mensal} + \text{sem desafio}$) **separam mais** (maior diferença em pp, isolando altíssimo risco), mas reduzem o tamanho do grupo ($n$).
  * **Hipóteses simples** (ex.: $\le 2\text{ meses de casa}$ ou $\text{plano mensal}$) **cobrem mais** (capturam 88% a 92% de todo o churn), mas diluem a separação.
  * **Síntese:** *Uma boa persona equilibra as duas coisas — separa com clareza quem está em risco e cobre uma fatia relevante do problema.*

### 4. O Arco da História Executiva: Os 6 Blocos do Cartão de Persona
Para apresentar uma persona de forma executiva ao Conselho, o cartão deve ser estruturado em **6 blocos** divididos em duas funções:

#### Parte A — Os 3 primeiros blocos CONTAM a história:
1. **Setup (*Quem é em estado normal*):** Perfil comportamental e contratual objetivo na base (ex.: tempo de casa, tipo de plano, frequência de treinos, engajamento social/modalidade).
2. **Conflito (*O que os dados mostram que cria tensão*):** O choque numérico de saída ou desengajamento daquele grupo frente ao comportamento esperado.
3. **Resolução (*O que aprendemos sobre o churn*):** A síntese do mecanismo comportamental que explica por que esse grupo sai (ex.: falha de formação de hábito no primeiro mês ou ausência de vínculo social/comunidade).

#### Parte B — Os 3 últimos blocos DEFENDEM a história diante do Conselho:
4. **Evidência (*O número que sustenta*):** Tamanho ($n$ e $\%$ da base), taxa de churn comparada ao restante da base (diferença em pp), volume de cancelamentos/receita em risco e cobertura do churn.
5. **Decisão (*Gatilho $\cdot$ Ação $\cdot$ Hipótese a testar*):**
   * **Gatilho:** Quando acionar (ex.: 7 dias sem treino/desafio ou janela pré-renovação).
   * **Ação:** Qual intervenção aplicar e por qual canal (ex.: convite a desafio, plano personalizado, pausa, oferta).
   * **Hipótese a testar:** Meta de redução esperada (ex.: $-X\text{ pp}$ de churn) validada com **grupo controle**.
6. **Limite (*O que ainda não dá para afirmar*):** Restrições metodológicas e de dados (ex.: viés de seleção vs. causalidade, dados medidos apenas no cadastro/onboarding, ponto cego dos cancelamentos em lojas Apple/Google).

### 5. Os Três Formatos de Entrega e Suas Audiências
Cada entregável da Semana 5 conversa com uma audiência distinta e exige um formato específico:

| Formato | Audiência Principal | Estrutura e Foco |
| :--- | :--- | :--- |
| **1. Mini Deck Analítico** | Liderança Técnica e Produto | **3 a 5 slides.** Gráfico no centro (padrão *"1 Tabela + 1 Gráfico + 3 Frases"*). Trilha de Tecnologia. |
| **2. Cartão de Persona** | Conselho, Marketing e Retenção | **1 cartão por persona.** Nome descritivo no centro, lido em **10 segundos**, com os 6 blocos (*Setup, Conflito, Resolução, Evidência, Decisão, Limite*). |
| **3. Relatório Executivo (*Artefato 1*)** | Camila Ferraz (VP) e Conselho | **4 a 6 páginas.** Consolida segmentos, cartões de persona, hipóteses, priorização e limitações (*Customer Segmentation Report*). |

### 6. As Cinco Regras Obrigatórias para o Cartão de Persona
1. **Regra 1 (Rastreabilidade Total):** Todo número citado no cartão vem estritamente do arquivo/base oficial. Se uma informação não veio dos dados, ela deve estar declarada no campo **Limite**.
2. **Regra 2 (Nome Comportamental, Sem Ficção):** Usar **nome descritivo do comportamento** (ex.: *"O novato que não se conectou"*, *"Adormecidos sem hábito"*), **nunca nome de pessoa inventada** ("Mariana", "Roberto") e **sem foto**.
3. **Regra 3 (Demografia Não é Gatilho):** Idade e gênero apenas descrevem o perfil; **não são gatilho de ação** (respeitando acionabilidade e LGPD).
4. **Regra 4 (Decisão Experimental):** Toda decisão precisa conter obrigatoriamente **gatilho + ação + uma hipótese de efeito "a testar"** (com grupo controle).
5. **Regra 5 (Zero Vazamento Temporal):** Proibido usar variáveis contaminadas pelo desfecho, como frequência do mês corrente pós-cancelamento ou meses até o fim do contrato mascarando o plano.

### 7. Ponte para a Priorização Executiva: Matriz Valor $\times$ Risco (Aula 5)
* *"Persona primeiro, prioridade depois."* — Após consolidar as 3 a 4 personas com indicadores de **risco (churn)** e **valor (tempo de casa, receita líquida/LTV, gastos extras)**, a priorização estratégica avança para o mapeamento na matriz **Valor $\uparrow \times$ Risco $\rightarrow$**, detalhado no Playbook Prático da Aula 5 a seguir.

---

## 🧭 Aula 5 (Playbook Prático) — Da Persona com Dados à Priorização de Recursos sob Restrição Real

> **Síntese metodológica extraída dos exercícios práticos da Aula 5:** Como transformar uma base bruta de clientes em segmentos acionáveis, narrativas executivas em "Seis Caixas" e alocação ótima de recursos escassos de CRM/CS.

### 1. Preparação e Higiene Analítica (Antes de Cruzar Dados)
1. **Integridade na Ingestão dos Dados:**
   * Antes de qualquer cálculo, garantir que separadores decimais (ponto vs. vírgula) e tipos de variáveis não corrompam colunas financeiras ou de frequência na abertura do arquivo.
2. **Eliminação de Vazamento de Dados (*Data Leakage*):**
   * Nunca construir personas ou gatilhos usando variáveis que são sintomas do evento já consumado (ex.: *frequência no mês atual do cancelamento* ou *meses restantes para o fim do contrato*).
   * Usar exclusivamente variáveis **estruturais ou de histórico consolidado** até o corte (canal de origem/indicação, tipo de contrato, engajamento em comunidades/desafios, tempo de casa acumulado, frequência histórica e gasto complementar).
3. **Separação Estrita entre Demografia e Comportamento:**
   * Idade, gênero ou localização servem apenas para **descrever** quem é o grupo, mas **nunca devem ser o gatilho de uma ação**. O que aciona uma intervenção de negócio é sempre um **marco comportamental ou contratual**.

### 2. Etapa 1 (Breakout 1): Da Base Bruta ao Cartão de Persona
Em vez de personas ficcionais, construir **Personas Comportamentais Baseadas em Dados** olhando a base em **duas frentes complementares**:
* **Frente A (Porta de Entrada / Onde mora o Risco):** Clientes recém-chegados onde o hábito ainda não se formou.
* **Frente B (Quem Ficou / Onde mora o Valor):** Clientes maduros onde estão a receita recorrente, o *upsell* e o risco oculto de acomodação.

#### Passo 1.1 · Filtrar e Validar (As 5 Métricas Obrigatórias de Separação)
Para cada recorte candidato a persona, calcular sempre:
1. **Tamanho ($n$ e $\%$ da base):** $\text{Volume do grupo}$ e $\frac{n}{N_{\text{total}}}$ (verifica se justifica uma régua dedicada).
2. **Taxa do evento no grupo ($\text{Churn}_{\text{grupo}}$):** $\frac{\text{eventos no grupo}}{n}$.
3. **Taxa do evento no resto da base ($\text{Churn}_{\text{resto}}$):** $\frac{\text{eventos totais} - \text{eventos no grupo}}{N_{\text{total}} - n}$.
4. **Diferença em pontos percentuais ($\Delta\text{ pp}$):** $\text{Taxa do grupo} - \text{Taxa do resto}$.
   * *Leitura:* Diferenças muito **positivas** revelam **focos de risco**; diferenças muito **negativas** revelam **fatores de proteção**.
5. **Cobertura do problema ($\text{\% do Churn Total}$):** $\frac{\text{eventos no grupo}}{\text{eventos totais da base}}$ (mostra qual fatia da dor total da empresa está concentrada naquele recorte).

#### Passo 1.2 · Medir o Valor e Projetar na Escala Real da Operação
* Comparar os indicadores de valor do segmento (**tempo de retenção/lifetime**, **ticket líquido/gasto extra**, **tipo de contrato** e **aquisição orgânica/indicação**) contra a **média/mediana geral da base**.
* **Projeção para a operação real:** Multiplicar o `% da base` pelo total de clientes ativos reais da operação (ex.: `14.753` pagantes ativos na Vitaliza) para dimensionar exatamente quantas pessoas terão de ser atendidas pelos canais.

#### Passo 1.3 · Narrar em "Seis Caixas" com Faixa-Âncora e Contrafactual
Todo cartão executivo deve caber em uma tela com **uma faixa-âncora no topo**:
> **`[Nome comportamental] · [n] · [% da base] · [taxa de churn] · [% de cobertura do churn]`**

Seguida pelos **6 blocos rigorosos**:
* **As 3 caixas que CONTAM a história:**
  1. **SETUP:** Quem é esse cliente em estado normal? (4 a 6 números extraídos exclusivamente do arquivo).
  2. **CONFLITO:** Qual é a tensão nos dados? **Comparar sempre com um contrafactual da própria base** (ex.: *"Mesmo entrando em desafio, cancela 67% — menos que os 80% de quem não entra, mas 44 pp acima do resto"*).
  3. **RESOLUÇÃO:** Qual é a tese de negócio que explica esse comportamento? O que essa persona ensina sobre retenção ou valor?
* **As 3 caixas que DEFENDEM diante do Conselho:**
  4. **EVIDÊNCIA:** O número central do Passo 1.1 que blinda a narrativa contra opiniões subjetivas (taxa do grupo vs. resto em `pp` + volume absoluto de perdas).
  5. **DECISÃO:** Estrutura tripla obrigatória: **Gatilho** (marco temporal/comportamental claro) $\cdot$ **Ação** (intervenção específica) $\cdot$ **Hipótese de efeito "a testar"** (meta em `pp` validada com **grupo controle**).
  6. **LIMITE:** Honestidade analítica — tudo o que o dado **não** mostra (viés de seleção vs. causalidade, motivo qualitativo da saída, uso semana a semana) entra explicitamente aqui para evitar decisões cegas.

#### Passo 1.4 · Pré-Classificação no Quadro Coletivo (As 5 Zonas)
Antes de alocar orçamento, posicionar cada cartão em uma das **5 zonas**:
* **Risco alto** | **Risco médio** | **Oportunidade** | **Não acordar** *(clientes antigos, fiéis e de baixo uso, onde o contato ativo pode lembrá-los de cancelar — Sleeping Dogs)* | **A validar** *(faltam dados ou $n$ suficiente para decidir)*.

### 3. Etapa 2 (Breakout 2): Da Persona à Prioridade sob Restrição Real
Boas análises falham quando ignoram a capacidade operacional. Antes de definir canais, listar as **restrições reais da empresa** (na Vitaliza: orçamento global de `R$ 40.000/mês`, teto de `1.500 msgs/mês` de WhatsApp a `R$ 0,40` e teto de `300 atendimentos/mês` de CS humano a `R$ 18,00`).

#### Passo 2.1 · Classificar os Dois Eixos e Declarar Explicitamente a Lente de Valor
* **Eixo de Risco (Alto, Médio, Baixo):** Baseado na taxa do grupo, diferença em `pp` para o resto e cobertura total do problema.
* **Eixo de Valor (Alto, Médio, Baixo):** Exige **declarar explicitamente a lente utilizada**, pois a escolha muda o quadrante:
  * **Lente 1 — Valor Presente:** O que o cliente **já gerou** (tempo de casa acumulado, receita travada em contrato anual, gasto extra já realizado).
  * **Lente 2 — Valor Potencial (ou Valor em Risco de Aquisição):** O que a empresa **perde se ele sair agora** (CAC de `R$ 118,00` já pago que ainda não fez *payback* + LTV futuro em um grupo volumoso de entrada).

#### Passo 2.2 · Posicionar em Um Único Lugar da Matriz (4 Quadrantes + 2 Zonas Fora da Matriz)

| Posição | Critério (`Valor × Risco`) | Diretriz de Alocação de Recursos e Canais |
| :--- | :--- | :--- |
| **1. PRIORIZAR** | **Valor Alto $\cdot$ Risco Alto** | Janela curta de intervenção; concentra a maior fatia do orçamento de CRM, WhatsApp e CS humano. |
| **2. PROTEGER** | **Valor Alto $\cdot$ Risco Baixo** | Clientes que já ficam sozinhos; **não gaste desconto de retenção nem CS aqui**. Usar para programas de indicação (embaixadores), venda cruzada ou upgrade de contrato. |
| **3. MONITORAR** | **Valor Baixo $\cdot$ Risco Alto** | Cuidado: o custo de uma ação cara de retenção pode superar o valor recuperado. Usar automação leve (Push/E-mail) ou atuar no produto/onboarding. |
| **4. MANTER** | **Valor Baixo $\cdot$ Risco Baixo** | Canal barato institucional (Push/E-mail), sem esforço dedicado. |
| **5. FORA DA MATRIZ — NÃO ACORDAR** | *Rentáveis de baixa frequência (Sleeping Dogs)* | A melhor ação de CRM é **bloquear réguas automáticas de cobrança de uso** para não provocar cancelamento. |
| **6. FORA DA MATRIZ — A VALIDAR** | *Recortes com lacuna de dados / $n$ insuficiente* | Exigem descoberta ou coleta de dados antes de investir orçamento. |

#### Passo 2.3 · Cruzar Frentes e Aplicar as Duas Perguntas de Teste Final
Comparar as personas de Risco (Frente A) com as de Valor (Frente B) para garantir que os canais caros (CS e WhatsApp) não sejam desperdiçados em grupos gigantescos ou que já têm retenção natural próxima de 99%. Submeter cada decisão às **Duas Perguntas de Teste Final**:
1. **"O contato muda o desfecho, ou essa pessoa ficaria (ou sairia) de qualquer jeito?"**
   * *Objetivo:* Evita dar desconto para quem já ia ficar (*Garantidos*) ou incomodar quem está na zona *"Não acordar"* (*Sleeping Dogs*).
2. **"Uma ação cara, como o CS humano, está indo para o recorte que mais separa?"**
   * *Objetivo:* Garante que a capacidade humana limitada (ex.: 300 atendimentos/mês) atue exatamente no sub-recorte de maior diferença em `pp` e maior retorno financeiro líquido.

#### Passo 2.4 · Sintetizar na "Frase de Decisão" Padronizada
Fechar cada priorização em uma única linha executiva padronizada para o plano de ação:
> **`[Nome comportamental da Persona]` $\cdot$ `[Quadrante / Zona]` $\cdot$ `[Ação + Canal + Gatilho, com grupo controle]`**

---

## 🧭 Síntese Operacional: Como Aplicar este Guia nas Entregas

1. **Na Análise Exploratória (EDA) e Hipóteses (Semana 5):**
   - Estruturar todas as hipóteses nos **4 galhos MECE** com **Afirmação Causal + Métrica + Critério de Refutação**, calculando as **5 Métricas de Separação** ($n$ e $\%$, taxa no grupo, taxa no resto, $\Delta\text{ pp}$ e $\%$ de cobertura do churn).
   - Explicitar o que cada variável **não mede** e blindar a análise contra **vazamento temporal** (corte estrito em `30/09/2026`).
2. **No `Customer Segmentation Report` e nos Cartões de Persona (Semana 5):**
   - Priorizar variáveis de **comportamento e ciclo de vida** sobre demografia pura, olhando tanto a **Frente A (Porta de Entrada / Risco)** quanto a **Frente B (Quem Ficou / Valor)**.
   - Construir **3 a 4 segmentos/personas** sem usar a variável *target* de saída na clusterização, trazendo ao lado do churn os **indicadores de valor** e a **projeção na escala real da base**.
   - Avaliar os segmentos criados contra os **5 Critérios de Utilidade** (Mensurável, Substancial, Diferenciável, Acessível, Acionável).
   - Estruturar cada **Cartão de Persona** com a **faixa-âncora no topo**, seguindo as **5 Regras** e as **6 Caixas Executivas**:
     * **Contar a história:** *Setup (4–6 números)* $\cdot$ *Conflito (com contrafactual da base)* $\cdot$ *Resolução (tese de negócio)*
     * **Defender no Conselho:** *Evidência ($\Delta\text{ pp}$ + perdas)* $\cdot$ *Decisão (Gatilho + Ação + Hipótese a testar com grupo controle)* $\cdot$ *Limite (honestidade analítica)*
   - Declarar explicitamente o critério de valor (**Valor Presente vs. Valor Potencial**), posicionar cada persona na **Matriz Valor $\times$ Risco** (*Priorizar, Proteger, Monitorar, Manter* ou zonas fora da matriz: *Não Acordar* e *A Validar*), validar com as **Duas Perguntas de Teste Final** e fechar com a **Frase de Decisão padronizada**.
3. **No Plano de Intervenção e App Preditivo-Generativo (Semana 10):**
   - Resolver o dilema **Caminho A vs. Caminho B** mostrando como a arquitetura preditiva-generativa contorna o ponto cego dos cancelamentos em loja e evita acordar *Sleeping Dogs* (via análise de *uplift* da campanha de agosto).
   - Traduzir os achados para a linguagem de cada executivo do Board (CFO, Produto, CS e CTO) com cálculo rigoroso de ROI dentro do orçamento de `R$ 40.000/mês`.

---

## 🎯 Aula 6 — Da Predição à Ação: Como um Líder Lê a Saída de um Modelo de Risco
**Fontes:** `materiais-aulas/Negócio_M2_MBA_IA_Dados_Aula8.pdf` (págs. 1–54) e `Negócio_M2_MBA_IA_Dados_Aula7.pdf` (págs. 24–44), Prof. Fábio Cássio-de-Souza. *(Nota: `Negócio_M2_MBA_IA_Dados_Aula6.pdf` é uma cópia do deck da Aula 5 de Tecnologia).*

### 1. O Que é um Score e Por Que Predição Barateia, Julgamento Não
* **Score entre `0` e `1`:** O classificador devolve uma probabilidade estimada com base em padrão histórico (ex.: `0,10` aposta na permanência; `0,50` zona de incerteza; `0,90` aposta na saída). **Não é diagnóstico nem certeza** (*"Pedro tem 73% de chance de cancelar se nada mudar"*, nunca *"Pedro vai cancelar"*).
* **Três leituras possíveis para a mesma probabilidade (73%):** Os 3 cenários ao vivo (médico, aeroporto, investimento) provam que **a mesma probabilidade gera decisões opostas conforme o contexto, o custo do erro e o apetite de risco**.
* **Economia da IA (*Prediction Machines* — Agrawal, Gans & Goldfarb, HBR 2016):**
  * Quando o custo da **predição** cai (o modelo gera scores em segundos), o valor dos seus complementos **sobe**: **julgamento humano** (threshold, riscos, objetivos explícitos), **dados de qualidade** e **capacidade de agir**.
  * *"Threshold é escolha do Conselho, não do modelo."*

### 2. Recap Executivo das Métricas do Modelo (Para Defender no Board Deck)
1. **Matriz de Confusão (2×2):** Separa **Falso Positivo (FP / alarme falso)** de **Falso Negativo (FN / churner passou batido)**.
2. **Precision vs. Recall:**
   * *Precision:* Dos que o modelo alertou, quantos cancelaram mesmo? (Minimiza ações desperdiçadas).
   * *Recall (Revocação):* Dos que realmente cancelaram, quantos o modelo pegou? (Minimiza perda de LTV).
   * Trade-off inevitável: mover o threshold para a direita aumenta Precision e derruba Recall.
3. **ROC-AUC e PR-AUC (`0,5` a `1,0`):** Medem se o modelo separa bem quem cancela de quem fica, **independentemente do threshold escolhido**.

### 3. Os Três Riscos Estruturais de Gestão de Algoritmos (O Modelo é Literal e Míope)
* **Algoritmos otimizam exatamente o que você pediu — e ignoram objetivos implícitos:**
  1. **Literal (Netflix Prize, 2006–2009):** BellKor venceu com `+10,06%` de precisão para recomendar **DVDs**, mas a empresa migrou para **streaming**. O algoritmo campeão nunca foi implementado porque ninguém parou para perguntar se o problema ainda existia.
  2. **Míope (Google, 2018–2019):** Instruído a maximizar **cliques**, o modelo aprendeu que raiva/medo/clickbait geram cliques e degradou a qualidade. *Objetivo implícito (conteúdo confiável) não é objetivo real.*
  3. **Sem Contexto (Boston / Yelp, 2013):** Reduziu inspeções sanitárias em `40%`, mas sub-inspecionou bairros periféricos com poucos usuários no Yelp. *Eficiência e equidade não são a mesma função — só aparecem no resultado quando entram como restrição explícita.*
* **Ruído vs. Viés (*Noise: A Flaw in Human Judgment* — Kahneman, Sibony & Sunstein, 2021):**
  * Viés é erro sistemático; **ruído** é inconsistência aleatória humana (`55%` de variação em prêmios de seguradoras, `44%` em valuations de analistas, `40%` de discordância entre radiologistas e `20%` do mesmo médico consigo mesmo).
  * Gap de execução (Forrester, 2024): `74%` das lideranças querem ser *data-driven*, mas só `29%` conseguem. O algoritmo traz consistência; o humano traz julgamento.

### 4. Critérios de Decisão sob Incerteza Aplicados ao Threshold
Quando não se conhece a probabilidade exata dos cenários futuros, a escolha do corte de score (ex.: `0,40` vs. `0,55` vs. `0,70`) expressa uma postura estratégica formal (Wald, 1945; Laplace, 1814; Luce & Raiffa, 1957):
* **Maximin (Pessimista — Threshold Alto, ex.: `0,70`):** Minimiza a pior perda possível (evita desperdiçar orçamento em falsos positivos). *Nota:* Quando o custo do Falso Negativo (`LTV R$ 287`) supera muito o do Falso Positivo (`< R$ 142`), proteger contra a pior perda pode justificar priorizar **Recall** (com filtro para *sleeping dogs*).
* **Laplace / Mínimo Arrependimento (Equilíbrio — Threshold Médio, ex.: `0,55`):** Trata cenários como igualmente prováveis e busca o equilíbrio entre custo e cobertura.
* **Maximax (Otimista — Threshold Baixo, ex.: `0,40`):** Busca o maior *upside* de receita salva, assumindo risco de saturar a operação/orçamento.

### 5. Score Sem Contexto Engana, Degradação e "Rocky Last Mile"
* **Mesmo score, decisões opostas:** No exemplo da aula, **Pedro (`0,73`)** é recém-entrante com queda brusca em cluster de `R$ 2,5M` em risco (prioridade máxima), enquanto **Júlia (`0,71`)** está num cluster 3× menor (`R$ 720k`). **Diego (`0,52`)** é o caso limítrofe a `0,03` abaixo do corte `0,55` (*"ficou de fora porque o Conselho aceitou o risco, não porque o modelo errou"*). **Cláudia (`0,38`)** é *sleeping dog* (falso negativo oculto). **Marina (`0,12`)** é engajada no plano anual.
* **Modelo é Foto, Não é Filme (Degradação):** O modelo captura o padrão histórico até a data de corte; se cliente, app ou concorrência mudam, o modelo envelhece (*drift*) e precisa de recalibração.
* **The Rocky Last Mile (Davenport, HBR 2013):** Predição correta sem ponte de comunicação para a diretoria resulta em relatório ignorado e bilhões perdidos. O **Board Deck** é essa ponte.

---

## 🧭 Aula 7 — Encontro de Orientação: Do Artefato 1 ao Threshold no Board Deck (`24/11/2026`)
**Fonte:** `materiais-aulas/Negócio_M2_MBA_IA_Dados_Aula7.pdf` (págs. 1–23), Profa. Natália Kloekner e Prof. Fábio Cássio-de-Souza.

* **Autoavaliação do Artefato 1 (Régua para virar o Slide 2):**
  1. Toda persona com número auditável vindo do arquivo (`n`, `%`, churn);
  2. Critério de valor declarado (**Presente** vs. **Potencial**);
  3. Campo **Limite** preenchido (ausência de logs granulares do Mixpanel e série temporal semanal de uso);
  4. Decisão *"a testar"* com gatilho, ação e grupo controle;
  5. Condensar 3 a 4 personas em uma única tela executiva (Slide 2).
* **Assimetria Financeira do Erro (Referência Case v2 da aula):**
  * **Falso Negativo (FN):** Churner não detectado = perda de **`R$ 287`** de LTV médio (caiu de R$ 412 no Q1 por alta do churn) + novo CAC de **`R$ 142`** para repor.
  * **Falso Positivo (FP):** Intervenção desnecessária = custo da ação (`< R$ 142`), **com alerta crítico para os `~8%` de *sleeping dogs*** (onde intervir pode despertar o cancelamento).
* **Entregável da Clínica (Ponte Negócios $\leftrightarrow$ Tecnologia em `26/11`):**
  * Formular a frase de compromisso: *"Para o segmento [X], acreditamos que [precisão / revocação] tem mais peso porque [razão]. Na quinta (26/11), queremos verificar [hipótese específica]."* — levando essa hipótese para calibrar o threshold no modelo da Tecnologia.

---

## 📋 Aula 8 — Clínica do Board Deck e Alinhamento de Números (`01/12/2026`)
**Fonte:** `materiais-aulas/Negócio_M2_MBA_IA_Dados_Aula9.pdf` (intitulado *Aula 8 · Trilha de Negócios · 01/12/2026*), Prof. Fábio Cássio-de-Souza.

* **Alinhamento de Referência das Aulas vs. Data Room:**
  * Nos materiais da Sprint 2 da Trilha de Negócios, os exemplos e contas de referência executiva adotam o **Case v2** (`~27.901` assinantes, churn `10,2%/mês` com meta de `6,0%`, ticket `R$ 39,90`, MRR perdido `~R$ 113,5 mil/mês`, LTV `R$ 287`, CAC `R$ 142`, LTV/CAC `2,02` vs. piso `3,0` da Série B, orçamento pedido ao Conselho de `R$ 600 mil`).
  * **Atenção para o nosso projeto (`AGENTS.md`):** Nossas análises empíricas e modelo preditivo usam os **dados reais do Data Room (`dados/brutos/` — `14.753` pagantes ativos, CAC `R$ 118`, teto CRM `R$ 40 mil/mês`)**; ao apresentar no Board Deck, declarar explicitamente a fonte de cada número (Data Room oficial / modelo do grupo vs. premissas do case) para manter consistência total.
* **Regra de Produção Desbloqueada:** Nenhum grupo deve ficar travado esperando o modelo final da Tecnologia — os **Slides 1, 2, 6** e a estrutura comparativa do **Slide 3** (prazo, risco, Strava) podem ser produzidos imediatamente, deixando marcadores para o *threshold*, métricas do modelo e ROI.
* **Checklist de Qualidade Executiva ("Vitrine"):** O Conselho entende o slide em **30 segundos**? Há **um número que salta**, **pouco texto**, **título que responde à pergunta (conclusão, não tema)** e **incerteza dita com todas as letras**?

---

## 🛠️ Aula 9 & Glossário — Design de Intervenção, Economia da Retenção e Personalização com GenAI
**Fonte:** `materiais-aulas/Negócio_M2_MBA_IA_Dados_Aula9_Glossário.pdf` (Glossário da Aula 8 *Design de Intervenção* + termos adiantados da Aula 9 *Personalização com GenAI*, `08/12/2026`).

### 1. Design de Intervenção e Playbook de Retenção
* **Três Níveis de Decisão:** **Estratégico** (Conselho escolhe Caminho A vs. B), **Tático** (CX escolhe o degrau da escada) e **Operacional** (Marketing executa o briefing).
* **Escada de Intervenção:**
  1. **Low-touch:** Automático e escalável, sem humano (push, e-mail por gatilho).
  2. **Mid-touch:** Assistido por pessoa seguindo processo (oferta, chat proativo, ligação estruturada).
  3. **High-touch:** Atenção individual de alto custo (contato humano dedicado para **LTV alto + Risco alto**).
* **Gatilho Observável:** Deve ser um sinal objetivo no dado (ex.: *"3 dias sem login + queda de frequência na semana"*), nunca um termo vago (*"desengajou"*).
* **Playbook de Retenção (Slide 5):** Tabela ligando `Segmento → Sinal/Gatilho → Canal → Oferta → Prazo de resposta`, respeitando as restrições de orçamento e capacidade.
* **Guardrails, Métrica de Sucesso e Gatilho de Escalonamento:** O que nunca fazer (ex.: não contatar *sleeping dogs*), o que conta como sucesso e quando pausar/escalar ao Conselho (ex.: se cancelamentos subirem após o disparo).

### 2. Economia da Retenção e Frameworks Estratégicos
* **Retenção como Linha de Resultado (P&L e Valuation):**
  * **Reichheld:** `+5 pp` de retenção podem elevar o lucro de `25%` a `95%`.
  * **CBCV (*Customer-Based Corporate Valuation* — McCarthy & Fader):** O valor da empresa é função de aquisição, retenção e receita por cliente; logo, plano de retenção é plano de *valuation* para a Série B.
  * **Receita Preservada:** Cliente retido aparece no financeiro como receita recorrente mantida, não apenas custo evitado.
  * **Custo Composto do Churn:** `10,2%/mês` acumula `~73%` da base substituída em 12 meses. **Early churn:** cancelamento antes da primeira renovação (`32,9%` dos cancelamentos na amostra didática tinham até 1 mês).
* **Laços de Berry (Berry, 1995):** Três vínculos que geram custo positivo de saída:
  1. **Financeiro:** Desconto/preço (fácil de criar e de copiar — onde a Vitaliza hoje depende).
  2. **Social:** Pertencimento, comunidade, grupos de treino, ranking entre amigos.
  3. **Estrutural:** Dados acumulados, histórico de rotas, *streaks* (caso **Duolingo**) que não migram para o concorrente (**fosso de dados** do Strava).
* **Motivação e Valor:**
  * **SDT (*Self-Determination Theory* — Deci & Ryan):** Autonomia, competência e pertencimento geram motivação **intrínseca** (durável), superior à motivação **extrínseca** (desconto).
  * **Elements of Value (Almquist, Senior & Bloch, 2016):** 30 elementos em 4 camadas (funcional, emocional, transformacional, impacto social) — o assinante compra uma versão melhor de si.
  * **Win-back sem desconto:** Reativar por relevância/conteúdo para proteger margem (ex.: e-mail da Netflix avisando nova temporada).
  * **North Star Metric:** Métrica de uso precoce que melhor antecipa retenção (ex.: Slack `2.000` msgs no 1º mês; Vitaliza: treinos/semana nas primeiras semanas).
  * **Anticase Peloton:** Laço preso ao objeto físico (bike) e não ao serviço/comunidade recorrente.
  * **People Analytics:** Mesma lógica preditiva e escada de intervenção aplicada à retenção de colaboradores (prevenção, não vigilância).

### 3. Personalização em Escala com GenAI e Governança
* **Personalização Cosmética vs. Real:** Trocar apenas o nome (*"Camila, sentimos sua falta!"*) é cosmético. Personalização real usa o **Tripé do Contexto**: **Quem é (persona) + O que fez (comportamento) + O que prediz (score)**. Se faltar um dos três, falha.
* **Mensagem Informativa vs. Prescritiva:** Informativa fala da empresa (*"Confira os treinos da semana"*); prescritiva diz **o que fazer, por que agora e o que a pessoa ganha**.
* **Explicabilidade Local (SHAP — Lundberg & Lee, 2017):** Importância **global** explica o modelo inteiro; importância **local** (SHAP) explica **aquele cliente específico**, fornecendo o motivo comportamental para a mensagem — **mas como o modelo mede associação e não causalidade, a mensagem sugere em vez de afirmar**.
* **Inversão do Gargalo e Economia de Tokens:**
  * Com GenAI, gerar texto custa quase zero; o recurso escasso vira **dado limpo, contexto e especificação** (evitando **Dívida de Dados** e **GIGO** — *"A IA personaliza o erro em escala se o dado estiver ruim"*).
  * **Paradoxo de Jevons (1865) e Efeito Rebote:** Token barato leva a disparar mais mensagens, saturando o recurso verdadeiramente escasso: **a atenção do cliente**.
  * **Moat de Dados & 5 Promessas (BCG, 2025):** *Empower me, Know me, Reach me, Show me, Delight me* (elo mais fraco costuma ser *Know me* por silos de dados). O modelo de IA é *commodity*; o *moat* é o dado proprietário + qualidade da especificação.
* **O Briefing de Personalização em 7 Campos (Contrato Negócio $\leftrightarrow$ Máquina):**
  Diferente do *prompt* técnico (CREATE, CO-STAR, RACE, RTF), o **briefing** é a especificação de negócio escrita antes pela área de Negócios (1 por persona prioritária):
  1. **Persona-alvo** (tamanho na base);
  2. **Dados de entrada** (comportamento, score, segmento);
  3. **Objetivo** (ação observável com prazo, ex.: *"voltar a uma aula esta semana"*, não *"engajar"*);
  4. **Tom / estilo** (amigável, sem culpa ou alarme);
  5. **Formato / canal** (alinhado ao playbook);
  6. **Comprimento** (ex.: até 150 palavras);
  7. **Restrições (*guardrails*)** (o que nunca dizer/prometer).
* **Governança, Privacidade e Risco Reputacional:**
  * **Tripé Business · Tech · Legal:** Business define *o quê*; Tech, *o como*; Legal/DPO, *até onde*.
  * **Responsabilidade Legal (*Moffatt v. Air Canada*, 2024):** A empresa responde por toda informação ou promessa falsa (**alucinação**) gerada pelo seu bot/GenAI. Quem assina o briefing é o **Editor-chefe da IA**, exigindo **curadoria humana (*human-in-the-loop*)** e teste ao vivo antes do disparo em massa.
  * **Personalização $\times$ Invasão (John, Kim & Barasz, HBR 2018):** O cliente aceita relevância, mas rejeita sensação de vigilância. Evitar dois gatilhos: (1) usar **dado de outro contexto** (parceiro externo) e (2) **inferir o não declarado** (caso Target/gravidez; na Vitaliza, nunca revelar que o modelo *"previu que você vai cancelar"*).
  * **LGPD Art. 11:** Hábito de exercício pode ser interpretado como **dado pessoal sensível (saúde)**, exigindo proteção reforçada e revisão na **Matriz de Risco Reputacional** (*estratégico, zona de teste, vigilância, não vale o risco*).

---

## 📑 Guia Oficial — Passo a Passo do Board Deck (Artefato 2)
**Fonte:** `materiais-aulas/Passo a passo · Board Deck Vitaliza (Artefato 2)v2.docx` (`24/11/2026`, Prof. Fábio Cássio-de-Souza).

* **Entregável:** Deck executivo de **6 slides** (HTML ou PPT), simulando a apresentação de Camila Ferraz ao Conselho (entrega em `18/12`), com peso na rubrica: **40% Segmentação e Intervenção**, **40% Racional Financeiro (ROI)**, **20% Alinhamento Ambidestro** (segmento do Slide 2, corte do Slide 4, playbook do Slide 5 e prompt do App da Tecnologia contando a mesma história).
* **Estrutura dos 6 Slides:**
  1. **Diagnóstico:** O que está acontecendo e por que agir agora?
  2. **Quem cancela:** 3–4 segmentos/personas com tamanho, churn, valor, quadrante e marcação de *sleeping dogs* (incluindo o que mudou desde o Artefato 1).
  3. **As duas apostas:** Tabela justa comparando Caminho A $\times$ Caminho B em impacto financeiro, prazo, risco e posicionamento frente ao Strava.
  4. **A recomendação:** Caminho escolhido, *threshold* calibrado, justificativa, quem fica de fora (por aceitação de risco) e marcos das primeiras 10 semanas.
  5. **Plano e métricas:** Playbook por segmento, fórmula aberta de ROI em **3 cenários (pessimista, realista, otimista)** variando a taxa de reversão (nunca 100%, incluindo **custos de IA: tokens + infra**), KPIs (*uplift* contra grupo controle) e ponto de reavaliação.
  6. **Riscos e contingências:** Os 3–4 riscos principais escolhidos com impacto em R$, sinal de alerta precoce e Plano B explícito.
* **8 Itens Obrigatórios de Autoria (Diferenciação de Grupo vs. Genérico):**
  1. Números do modelo do grupo (Slides 2, 4 e 5) com referência exata ao notebook (célula/gráfico);
  2. **3 clientes reais do arquivo** classificados pelo modelo (score, segmento, dentro/fora do corte e decisão);
  3. **Antes e depois do Artefato 1** no Slide 2 (pelo menos 1 mudança pós-devolutiva);
  4. **Frase de 24/11 e calibração de 26/11** no Slide 4 (threshold defendido antes vs. depois);
  5. **Captura de tela de mensagem gerada pelo App** do grupo para um dos 3 clientes (com segmento e score no prompt);
  6. **Planilha de ROI com fórmulas abertas** em anexo;
  7. **Diário de Decisões (Anexo A):** 5 a 8 entradas datadas, com alternativas descartadas e evidência;
  8. **Registro de Uso de IA (Anexo B):** ferramenta, finalidade, trecho proposto e o que o grupo manteve/mudou/descartou.
* **Diferencial Nota 9–10 (Excepcional):** Tese própria descoberta nos dados; melhor objeção do caminho descartado respondida com número; coerência ponta a ponta; análise de sensibilidade sobre a premissa mais frágil; escolhas explícitas (priorizar e descartar).


