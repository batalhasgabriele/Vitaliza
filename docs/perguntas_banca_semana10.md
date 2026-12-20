# Semana 10 · Perguntas prováveis da banca e respostas do grupo

20/12/2026 · case v1 · dev · rascunho com apoio de IA (Claude) para o ensaio coletivo

Cada integrante deve conseguir responder qualquer pergunta abaixo sem ler. As respostas citam a fonte para reproduzir o número. Ao ensaiar, registrar eventuais ajustes via commits e PRs no Git.

## Negócios

**1. Por que investir em B se o cupom teve efeito maior em agosto?**
Na faixa de score ≥ 20%, o cupom reduziu a perda em 8,6 pontos e o desafio em 7,0. Mas o cupom custa R$ 35,91 a cada resgate, inclusive a quem ficaria. Oferecido a todos os tratados, só se pagaria com cerca de 38 pontos (R$ 35,91 ÷ R$ 94,72). B não tem desconto: se paga com 1,294 ponto. Além disso, o desconto é a arma que o Strava iguala com mais facilidade. Fonte: `uplift_xgb.csv`, planilha `Acao_x_Publico_e_Escala`.

**2. De onde vieram os dez resgates de A?**
São uma hipótese do grupo para comparar exposição, não uma medição: o case não informa quantas pessoas pedem cancelamento pela web. Por isso a planilha mostra a sensibilidade (aba `Caminho_A_vs_B`, linhas 20 a 29): com metade dos resgates adicionais, A empata com 38 e supera B a partir de 79. Com 25% adicionais, nunca se paga.

**3. Por que 20% se 15% projeta retorno maior?**
O retorno de 15% supõe o mesmo ganho por pessoa com 24 segundos de revisão por mensagem, metade do tempo de 20%. A restrição é a revisão humana em 12 horas, não o orçamento. Começamos onde a revisão cabe e medimos o tempo real; a onda 2 testa baixar o corte onde o modelo mais erra, o Indoor (15%: +65 saídas de julho identificadas, 33 s por revisão).

**4. Como comprovar 2 pontos com um teste que detecta 4,8?**
Não comprovamos com uma onda, e dizemos isso ao Conselho. A onda 1 valida operação, custo, qualidade das mensagens e dano. Somadas seis ondas (5.886 por braço), o efeito detectável cai para 1,96 ponto. Provar que o ganho supera o equilíbrio exigiria cerca de 45 mil por braço, mais que a carteira; por isso a regra de escala exige ganho positivo no IC de 95% e estimativa acima de 1,294 ponto. Fonte: `poder_ondas.csv`, anexo G.

**5. Por que três meses de permanência?**
É hipótese, não medição. O slide 5 mostra a sensibilidade: um mês dá −R$ 583, dois dá +R$ 37, três dá +R$ 656. Por isso a permanência em D+90 é condição para levar a escala ao Conselho.

**6. Como distinguem persuadível de garantido?**
Individualmente, não distinguimos: o efeito causal individual não é observável. Decidimos por público, usando o efeito médio com controle (anexo E). O sorteio dentro de cada perfil mede o incremento; o score só ordena quem entra na fila. Anuais pouco ativos são o caso de "não perturbe": com contato, 28,3% saíram ou desligaram a renovação, contra 8,6%.

**7. O que faria o grupo abandonar B?**
Dano na semana 2 (descadastro ou desligamento 1 ponto acima do controle), teto do IC abaixo de 1,294 ponto, revisão humana acima do tempo disponível ou mensagem barrada chegando ao envio. Também trocaríamos por A se um teste no site mostrar 79 resgates ou mais por onda com metade adicionais.

## Tecnologia

**1. Por que a AUC cai de 0,923 para 0,650?**
Em todos os pagantes, plano e renovação desligada separam quase tudo: quem desligou a renovação sai em 95% dos casos. No público acionável (mensais com renovação ligada), restam só sinais de uso, e a tarefa é bem mais difícil. Reportamos a AUC operacional porque é nela que a decisão acontece.

**2. Por que XGBoost se a logística fica perto?**
Na fila real de 981 convites, o XGBoost encontra 208 perdas de julho, a Random Forest 205 e a logística 194. A logística vence no Top 300 (81 contra 76). A diferença vale cerca de R$ 150 por onda se o efeito for proporcional ao risco. É pequena e incerta: a logística fica como desafiante e contingência interpretável. Fonte: `modelos_capacidade.csv`.

**3. Por que o score médio é 18,65% e a perda 11,11%?**
O treino usa março e maio, que incluem o pico de abril (8,1%). No score bruto, o modelo superestima o nível (Brier 0,1024 vs. 0,0987 constante), mas ordena bem (3,8% a 31,6% por faixa). Aplicamos calibração Platt monotônica fora do treino de mar+mai (avaliada em 5 folds OOF em julho): a média calibrada converge a 11,11% e o Brier cai para **0,0955**, vencendo a constante sem alterar a ordenação nem a fila de 1.963 (corte 20% bruto ≡ 11,7% calibrado). A conta financeira usa sempre a taxa observada (17,54%).

**4. Qual foi o ganho preditivo da extração generativa (Objetivo 5)?**
Medimos empiricamente em `onboarding` seguindo a Aula 5 (`src/experimento_extracao_aula5.py`, ADR 037): schema JSON tipado (`tema`, `cita_prova`, `tem_prazo`) com `100%` de consistência (`Kappa = 1,00`) em 2 rodadas (`n = 200`) e cobertura de `100%` no público acionável via cache deduplicado (`1.635` strings por `R$ 0,48`, zero PII). Na ablação Mar+Mai → Jul (`5.509` mensais ligados), elevou a **AUC de `0,650` para `0,668`**, a **AP em `+0,0200` (IC 95% `[+0,0086; +0,0329]`, superando baseline e regras regex)** e capturou **`+13` perdas nos `981` convites** (~`+R$ 140/onda` hipotéticos vs. `R$ 0,48`–`4,28` de API). Os temas `performance` (`16,8%`), `estetica` (`15,8%`), `cita_prova` (`18,5%`) e `tem_prazo` (`17,0%`) confirmam o caso Júlia Almeida em escala (~2× o churn de `saude`/`mente`, `7,7%`). Mantivemos `modelo.joblib` congelado na Onda 1 para evitar viés de seleção em julho e promovemos a extração tipada como candidata #1 da Onda 2. Os ganhos anteriores de `A2`, `post` e `suporte` continuam atribuídos a regras.

**5. Como sabem que o Gemini personaliza bem?**
O motor (`app/motor.py`) envia apenas os 3 sinais comportamentais TreeSHAP que realmente variam na fila (sem constantes contratuais nem plano), somados a perfil, jornada, variedade e ritmo (`D001` e `D001_VET` recebem sinais e textos distintos no mesmo segmento). Na pré-avaliação automática (`avaliacao_mensagens.csv`), **8 de 8 mensagens vigentes** em `exemplos_gemini.json` foram aprovadas na 1ª tentativa (1 mensagem histórica de 17/12 segue barrada como evidência da regra de catálogo). A prova definitiva é a avaliação humana pelos dois revisores antes da onda 1.

**6. Como evitam que informação inventada chegue ao assinante?**
Quatro barreiras: instrução reforçada no prompt (contra novidades de catálogo e presunção de modalidade), 6 regras programáticas no código com 1 retry automático contabilizando 100% dos tokens, revisão humana obrigatória e ausência de disparo automático no app (que grava decisão, tempo e custo acumulado da sessão).

**7. Como a campanha de agosto afeta a avaliação de julho?**
O desfecho de julho atravessa a campanha. Restringindo aos mensais que ficaram no controle, sem intervenção: AUC de 0,636, precisão de 19,6% e recall de 47,8% (1.371 pessoas). O desempenho depende da população e das intervenções; validação independente só com dados após 29/11.

**8. Como cada integrante contribuiu?**
Responder com o diário do anexo A e o histórico de commits e PRs no Git. Não responder pelo colega.
