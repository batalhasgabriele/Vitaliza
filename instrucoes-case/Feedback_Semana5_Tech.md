# Correção · G09 · Case Vitaliza (entrega parcial, semana 5)

**Integrantes:** Antonio Stocche, Gabriele Batalha Silva, Igor Vitor Oliveira, Lorena Ferreira, Lorena Sapori
**Entrega:** [github.com/batalhasgabriele/Vitaliza](https://github.com/batalhasgabriele/Vitaliza), versão da `main` de 13/11/2026, e pasta no Google Drive com o relatório de negócios e um guia de leitura para o professor
**Numeração:** AdaLove G09 · resposta enviada como Grupo 10
**Escopo avaliado:** preparação, análise exploratória e clusterização

| Critério | Conceito |
| --- | --- |
| 1.1 Ambiente e contribuição | Atende parcialmente |
| 1.2 Documento executivo | Atende parcialmente |
| 1.3 Documentação técnica | Atende parcialmente |
| 2.1 Conteúdo | Atende parcialmente |
| 2.2 Storytelling | Atende parcialmente |
| 2.3 Conexão com o módulo | Atende |
| 3.1 Limpeza e preparação dos dados | Atende |
| 3.2 Análise exploratória de dados | Atende parcialmente |
| 3.3 Técnicas de segmentação | Atende |
| 3.4 Caracterização dos segmentos e contexto de negócio | Atende parcialmente |
| 3.5 Interpretação dos resultados e insights | Atende parcialmente |

---

## 1. Formato e organização

### 1.1 Ambiente e contribuição (Atende parcialmente)

O ambiente e a contribuição atendem em parte, porque a estrutura do repositório está boa, mas o ambiente tem dois problemas e a forma de trabalho do grupo tem três.

Os dados brutos ficaram fora do Git, as camadas de tratamento estão separadas, o código tem testes, o README diz por onde começar e o `AGENTS.md` dá ao agente o contexto do case e a regra de apresentar um plano antes de executar. Assim, outra pessoa consegue rodar e entender o projeto.

No ambiente, há dois problemas.

1. Há dados por pessoa num repositório público. A pasta de dados processados guarda e-mail, nascimento, cidade e os textos livres do onboarding, do suporte, da pesquisa e do feed, e qualquer pessoa com o link pode baixá-los. O próprio grupo definiu, no registro de limpeza e no README, que nada disso seria publicado. Há ainda cópias da mesma base em mais de uma pasta, diferentes entre si, e quem abre o repositório não sabe qual delas vale.
2. Versões superadas ficam ao lado das vigentes, como a curva de sobrevivência que o próprio grupo retirou, e há três arquivos de requisitos. Quem abre o projeto pode usar uma leitura já descartada e não sabe o que instalar.

| Integrante | Commits | Linhas adicionadas (sem as bases de dados) | PRs abertos | Revisões em PRs de colegas | Período |
| --- | ---: | ---: | --- | --- | --- |
| Gabriele | 12 | 7.170 | nenhum | nenhuma (integrou a `dev` na `main` duas vezes, sem PR) | 22/10 a 13/11 |
| Igor | 8 | 10.517 | 4, todos integrados por ele, sem revisão nem comentário | nenhuma | 04/11 a 13/11 |
| Lorena Ferreira | 2, em coautoria com o Claude | 2.107 | nenhum | nenhuma | 11/11 e 12/11 |
| Antonio | 1 (slides de uma aula) | 0 | nenhum | nenhuma | 10/11 |
| Lorena Sapori | 0 (1 commit de integração entre branches) | 0 | nenhum | nenhuma | 07/11 |

Na forma de trabalho, há três problemas.

1. Dois integrantes não aparecem com conteúdo próprio. Antonio aparece só com os slides de uma aula, e Lorena Sapori com uma integração entre branches. Todo o conteúdo vem de Gabriele, Igor e Lorena Ferreira, e a avaliação considera o que está registrado na entrega.
2. Ninguém revisou o que entrou na `main`. Os quatro PRs foram abertos e integrados pela mesma pessoa, sem revisão nem comentário, um deles 18 segundos depois de aberto, e a versão final entrou sem PR. Sem essa conferência, passaram os erros apontados em 1.3.
3. A versão final foi decidida sem o grupo. Em um dia, um integrante consolidou a entrega com o agente, reescreveu o trabalho das colegas e o levou para o histórico, inclusive uma proposta marcada como "aguardando discussão com o time", sem registro dessa discussão. As decisões estão assinadas "Igor (autorização) / Codex (implementação)". Com isso, saíram da entrega o teste de robustez (ver 3.3) e o retrato dos segmentos (ver 3.4) que a colega tinha feito.

**Para ajustar**

- Tirar do Git os dados por pessoa e manter uma cópia só de cada base, como manda a regra do próprio grupo.
- Levar para o histórico o que foi superado e deixar um único arquivo de requisitos.
- Dar a cada integrante uma frente própria, com commits ao longo da etapa, inclusive a Antonio e a Lorena Sapori.
- Exigir que cada PR seja revisado por quem não o abriu, com comentário e conferência antes de integrar.
- Discutir com o grupo e registrar a decisão antes de refazer o trabalho de um colega.

### 1.2 Documento executivo (Atende parcialmente)

O executivo atende em parte. Os títulos dizem o achado e os números têm origem, mas o texto foi escrito para um revisor técnico e mostra pouco dos segmentos, por quatro motivos.

1. O jargão aparece sem tradução (ITT, p ajustado, "ICs não simultâneos", silhueta, ARI, log1p, z-score, "Bronze", "saída composta"), e quem decide na Vitaliza não consegue tirar a conclusão sozinho.
2. Um dos cinco slides do mini deck trata da qualidade dos dados, assunto da equipe técnica, e quase toda frase traz uma ressalva ("não comprova", "não prova"). O leitor termina sem saber o que o grupo concluiu.
3. Os segmentos não aparecem como pessoas. O perfil de cada um se resume a três números (treinos por mês, semanas com treino e renovação desligada), e as três páginas de personas do relatório executivo repetem, palavra por palavra, os mesmos parágrafos. Quem lê não sabe quem está em cada grupo nem o que oferecer a ele.
4. O relatório de negócios é mais direto, mas também é um diagnóstico de churn, com a carteira num slide e os segmentos descritos pela saída. A manchete compara 28,5% de saída dos mensais em 90 dias com 0,9% dos anuais. Como o anual não vence nesse prazo, a diferença vem em boa parte da duração do contrato, e a manchete leva o diretor a concluir que o anual retém mais, o que o número não mostra (ver 3.5).

**Para ajustar**

- Abrir o executivo pelos segmentos (quem são, quantos são, como treinam, em que plano e canal), em linguagem de negócio.
- Traduzir o jargão.
- Juntar as ressalvas num bloco de limites e tirar o processo do executivo.
- Retirar a manchete dos 90 dias do relatório de negócios ou refazê-la comparando planos com a mesma exposição.

### 1.3 Documentação técnica (Atende parcialmente)

A documentação atende em parte. É organizada, mas boa parte foi escrita por agentes e entrou sem revisão do grupo, e por isso traz afirmações falsas e conclusões que não valem para esta base.

Está certo dar a cada tratamento do registro de limpeza um código, o critério e as linhas afetadas, e a cada decisão um autor, um status e as alternativas, porque isso permite refazer o trabalho.

A falta de revisão aparece em quatro pontos.

1. Os documentos de conferência e de plano dizem que a publicação no Drive e a submissão no AdaLove não foram feitas, mas o relatório de negócios já estava no Drive antes da versão final. É o agente narrando a própria sessão, e o leitor recebe uma informação falsa como fato.
2. A decisão 005, dada como implementada, manda descartar "gênero e telefone" e diz que a idade tem poder de discriminação. A frase vem de uma aula que usou outra base. A Vitaliza não tem telefone, e a decisão 006 do próprio grupo registra a idade sem sinal (AUC de 0,51).
3. A mesma história está em cinco documentos (ver 2.2), ao lado de versões superadas, e o índice de decisões ganhou uma segunda tabela no meio das instruções. O leitor não sabe qual documento vale, e uma correção feita num deles não chega aos outros.
4. Há erros que uma conferência pegaria, como "1.27" no lugar de 1.270 numa tabela do relatório de segmentação.

A única revisão crítica feita por uma pessoa, os pontos de atenção de uma integrante, foi para o histórico com parte dos problemas ainda sem tratamento (ver 3.1 e 3.3).

**Para ajustar**

- Pedir a outro integrante que revise cada documento antes de ele entrar na `main`.
- Apagar o que o agente narrou da própria sessão.
- Conferir contra a base da Vitaliza o que veio das aulas, a começar pela decisão 005.
- Deixar cada assunto num documento só e refazer o índice de decisões.

---

## 2. Qualidade da entrega

### 2.1 Conteúdo (Atende parcialmente)

O conteúdo atende em parte. Os números estão certos, mas a entrega trata do churn, quando esta etapa pede que ela mostre quem são os assinantes e em que segmentos eles se dividem.

As contas, os pagantes no corte e a série de churn conferem com o enunciado, e cada análise diz a população que usa, o que dá confiança nos números. O grupo também mostra algo que o case não dava, a concentração da renovação desligada no Hábito Fraco.

O foco no churn aparece em três fatos.

1. O documento principal declara que "o problema central é o churn" e que os segmentos "organizam a investigação desse problema".
2. A primeira exploração ranqueou sinais preditivos de saída antes de existir segmento, e uma decisão sobre modelagem preditiva veio antes da segmentação.
3. Dos 5 gráficos do mini deck, 3 são de churn ou de campanha, e nenhum gráfico do executivo ou do documento principal mostra o perfil dos segmentos.

O guia da semana pede que a exploração busque padrões ligados ao churn, e isso está feito, mas pede também que ela sustente a segmentação, e essa parte faltou. O leitor termina sabendo quem cancela, sem saber quem são os clientes da Vitaliza.

**Para ajustar**

- Começar a entrega por quem são os assinantes e pelos segmentos, com o churn como leitura dos segmentos.
- Reescrever o enquadramento do documento principal nessa ordem.

### 2.2 Storytelling (Atende parcialmente)

O storytelling atende em parte, por três motivos, embora o documento principal tenha uma sequência clara, do contexto às prioridades, e os títulos do mini deck digam o achado.

1. A história é a do churn, quando esta etapa pede a dos assinantes e dos segmentos (ver 2.1).
2. As variáveis do K-Means aparecem pela primeira vez no método, sem passar pela exploração. O leitor não sabe por que elas foram escolhidas e precisa aceitar a escolha sem ver o dado que a justifica.
3. A mesma história está em cinco documentos paralelos (documento principal, mini deck e relatórios executivo, de segmentação e de negócios), com recortes diferentes, e o leitor não sabe qual é a referência. O executivo, além disso, tem a mesma profundidade técnica da documentação (ver 1.2).

**Para ajustar**

- Contar uma linha só, da base à exploração dos assinantes, às variáveis escolhidas pelo que a exploração mostrou, aos segmentos e ao que fazer com eles.
- Manter um documento principal e fazer os outros apontarem para ele.

### 2.3 Conexão com os conteúdos do módulo (Atende)

A conexão atende, porque o grupo aplica no trabalho o que as aulas ensinaram. O arquivo de contexto pede plano antes da execução, as decisões são registradas, as dimensões de qualidade organizam a conferência dos arquivos, as hipóteses têm critério de refutação, e silhueta e Davies-Bouldin são lidos com o sentido certo. O que vem de fora do módulo, como a leitura da campanha por intenção de tratar, chega justificado.

Faltou aplicar o que o módulo ensina sobre o uso da IA. O módulo trata a IA como ferramenta, com o grupo pedindo, conferindo e decidindo, mas os registros mostram o agente decidindo com a autorização de uma pessoa e refazendo o trabalho de colegas. Não há registro de aprovação nem de conferência do plano pelo grupo, e foi assim que entraram os erros apontados em 1.3.

**Para ajustar**

- Registrar, em cada trabalho com o agente, o plano, a aprovação do grupo e a conferência do resultado.
- Deixar as decisões com o grupo e usar o agente para executar o que foi decidido.

---

## 3. Qualidade da análise de dados e segmentação

### 3.1 Aplicação das técnicas de limpeza e preparação dos dados (Atende)

A limpeza atende. Ela tratou as armadilhas da base com critério e mediu o efeito de cada tratamento, mas deixou três pendências.

Está certo registrar as linhas afetadas por cada tratamento. Na tabela de treinos, as 1.254.475 linhas brutas viraram 1.241.461 atividades válidas, com uma marca para cada motivo de exclusão, e qualquer número da análise pode ser refeito desde a base bruta.

Também está certo reconstruir a situação do assinante pelos eventos, porque o retrato de 30/09 traz informação do futuro para os cortes passados. No corte de 31/07, o retrato erraria o estado de 823 dos 2.250 assinantes com renovação desligada, já que 754 deles ainda tinham a renovação ligada e 69 nem assinavam. A regularidade usa os treinos de todas as origens, e assim quem treina com relógio não parece treinar menos, como aconteceria com a tabela de uso mensal.

As pendências são três.

1. Os 959 pares de contas com o mesmo e-mail, mudando só maiúsculas e minúsculas (1.918 contas), não foram tratados, e a mesma pessoa pode estar contada duas vezes.
2. As divergências de abril e as cinco da renovação seguem sem causa, e não se sabe se afetam os números de churn.
3. A armadilha da tabela de uso mensal, que deixa de fora os treinos do relógio, não está no registro de limpeza, e quem reusar a tabela não vai saber do problema.

**Para ajustar**

- Tratar as contas com e-mail repetido.
- Fechar as divergências de abril e da renovação, ou explicar o efeito delas.
- Registrar a armadilha da tabela de uso mensal no registro de limpeza.
- Tirar do Git os dados por pessoa (ver 1.1).

### 3.2 Análise exploratória de dados (Atende parcialmente)

A exploração atende em parte. O que foi feito está cuidadoso, mas faltou explorar os assinantes e as variáveis do K-Means, que é o que esta etapa pede.

Está certo ler os extremos de distância por modalidade. Na base toda, a regra de Tukey marca todo treino acima de 17,08 km, e 73.120 dos 81.775 treinos marcados são de pedal, 78% de todos os treinos de pedal. Como a mediana do pedal é de 25,66 km, o pedal típico seria tratado como erro. Também está certo controlar a correlação entre sessões e minutos pelo número de treinos. Ela cai de 0,88 para 0,02, o que mostra que as duas medidas refletem quantos treinos a pessoa fez.

Faltaram três coisas.

1. Descrever a base de assinantes (plano, canal, aquisição, idade, região, relógio, tempo de casa). A comparação entre ativos e cancelados saiu na consolidação, e nada a substituiu. Sem esse retrato, o leitor não conhece a carteira antes de vê-la dividida, e os segmentos não podem ser comparados com a base.
2. Explorar as cinco variáveis do K-Means. Nenhum dos cinco gráficos do documento principal mostra a distribuição delas, e o leitor não vê assimetrias, extremos ou zeros que mudam o agrupamento, como o zero de quem não treinou (ver 3.3).
3. Justificar o log e o corte de extremos com um gráfico. As duas transformações mudam os grupos (ver 3.3), e a entrega não mostra por que eram necessárias.

**Para ajustar**

- Descrever a base de assinantes e ler cada distribuição antes de comparar quem saiu com quem ficou.
- Explorar as variáveis do K-Means na mesma população e na mesma janela de 84 dias em que serão agrupadas.
- Incluir o gráfico que justifica o log e o corte de extremos.

### 3.3 Aplicação das técnicas de segmentação (Atende)

A segmentação atende, porque o K-Means foi montado e validado com critério, mas há quatro pontos que afetam a leitura dos segmentos.

As cinco variáveis (intenção de dias de treino por semana, treinos por mês, regularidade, número de modalidades e proporção ao ar livre) não usam nada que indique saída, e os segmentos não carregam o resultado que depois se quer explicar. O pré-processamento foi ajustado só na população de treino e refeito em cada reamostragem, e o k foi comparado de 2 a 8 por quatro medidas. O modelo foi ajustado em maio e aplicado a julho antes de olhar a saída, o que mostra que os grupos se repetem em outro período sem usar informação do futuro.

Os pontos a corrigir são estes.

1. Duas variáveis medem quase a mesma coisa. Treinos por mês e regularidade medem frequência, e a frequência passa a pesar o dobro. O Atleta ao Ar Livre e o Treino em Casa Guiado têm a mesma frequência (medianas de 10,5 e 10,1 treinos por mês e de 91,7% das semanas com treino) e se separam só pela proporção ao ar livre (81% contra 14%). A intenção declarada e o número de modalidades não aparecem no perfil, e não se sabe o que acrescentam.
2. Quem não treinou recebe 0% ao ar livre, o mesmo valor de quem só treina em casa. Para o K-Means, as duas pessoas ficam iguais nessa variável, e a falta de treino passa a contar como preferência por treinar em casa. O grupo registra o risco, mas mantém a variável assim.
3. A escolha de k = 3, dentro da faixa de três a quatro segmentos do guia, não discute as alternativas. Com k = 2, a silhueta é maior e o Davies-Bouldin menor que com k = 3 (0,49 contra 0,35 e 0,89 contra 1,13), e com k = 5 a silhueta também é maior (0,37), com o menor grupo em 8,8%. Ficar em três pelo guia é legítimo, mas o leitor não sabe o que k = 2 e k = 5 separam, e o gráfico do cotovelo e da silhueta não está na entrega, só a tabela.
4. A robustez não foi retestada. Na proposta anterior, com as mesmas cinco variáveis, os grupos mudavam muito com outro escalonamento ou sem o log (ARI de 0,20 com RobustScaler e de 0,26 sem o log, numa escala em que 1 indica os mesmos grupos). A consolidação não refez esse teste e usou só cinco reamostragens, e não se sabe se os segmentos dependem da forma de escalonar.

**Para ajustar**

- Rever a redundância entre treinos por mês e regularidade e verificar o que a intenção declarada e o número de modalidades acrescentam.
- Marcar a ausência de treino ou deixar quem não treinou fora do cálculo da proporção ao ar livre.
- Dizer o que k = 2 e k = 5 separam e incluir o gráfico do cotovelo e da silhueta.
- Refazer o teste de escalonamento e aumentar o número de reamostragens.

### 3.4 Caracterização dos segmentos e contextualização com o negócio (Atende parcialmente)

A caracterização atende em parte, porque os segmentos são descritos só pelo comportamento e pela saída, e faltou mostrar quem são as pessoas. O tamanho (6.797 assinantes no Atleta ao Ar Livre, 5.109 no Treino em Casa Guiado e 2.847 no Hábito Fraco) e a receita mostram o peso de cada um na carteira. Há três problemas.

1. Faltou o retrato das pessoas. A descrição para na frequência, na regularidade, na proporção ao ar livre e na renovação desligada, sem plano, canal, tempo de casa, objetivo do onboarding, idade ou relógio, e sem dizer o que não diferencia os grupos. Quem lê não sabe quem está em cada grupo nem o que oferecer a ele. Esse retrato existe numa tabela da proposta de 11/11 que ficou nas saídas do repositório, mas não entrou na caracterização. Nela se vê que canal e relógio quase não variavam entre os segmentos (aquisição orgânica entre 31% e 32%, sem relógio entre 61% e 62%) e que a modalidade principal separava bem (força em 49% do Treino em Casa e em 0% do Atleta).
2. As hipóteses e as decisões de cada segmento são todas de cancelamento, e a entrega não diz o que os segmentos significam para produto, conteúdo e comunicação.
3. O nome "Treino em Casa Guiado" não tem base no dado. O próprio grupo avisa que ele não prova uso de orientação guiada, e o nome faz o leitor supor um comportamento que a análise não mostrou.

**Para ajustar**

- Descrever cada segmento também pelo que ficou fora do modelo.
- Mostrar o que diferencia e o que não diferencia os grupos.
- Ligar cada segmento a produto, conteúdo e comunicação, além da retenção.
- Trocar o nome "Treino em Casa Guiado" por um que o dado sustente.

### 3.5 Interpretação dos resultados e insights (Atende parcialmente)

A interpretação atende em parte. Há leituras certas, mas a ordem de risco depende da coorte escolhida, uma manchete compara planos que não podem ser comparados e falta dizer o que cada segmento significa para a empresa.

Está certo mostrar que o Hábito Fraco tem a maior taxa de saída sem concentrar as saídas. Na coorte de julho, entre os assinantes com renovação ligada, saíram em 60 dias 23,7% do Hábito Fraco e 12,3% do Atleta ao Ar Livre, mas o Hábito Fraco somou 20,5% das saídas e o Atleta, 49,7%. Uma ação só no grupo de maior taxa deixaria de fora a maior parte de quem sai. Também estão certas a concentração da renovação desligada no Hábito Fraco (1.715 dos 2.255 casos) e a leitura cuidadosa da campanha de agosto, que não atribui efeito ao cupom.

Os problemas são três.

1. A ordem de risco muda com a coorte, e o texto principal não diz isso. Em maio, saíram 19,7% do Atleta e 14,8% do Hábito Fraco, e o Atleta respondeu por 64% das saídas. A inversão aparece só nas notas de um slide, a manchete se apoia em julho, e o leitor pode priorizar o segmento errado.
2. A comparação de saída em 90 dias entre mensal e anual não informa, porque o anual não vence nesse prazo. O documento principal faz a ressalva, e o relatório de negócios usa o número como manchete sem ela (ver 1.2).
3. A interpretação fica cercada de conferências e ressalvas, e o leitor não sai sabendo o que cada segmento significa para a empresa.

**Para ajustar**

- Trocar parte das conferências por uma leitura do que cada segmento significa para a Vitaliza.
- Levar a inversão entre maio e julho para o texto principal e dizer o que ela muda na leitura de risco.
- Comparar planos com a mesma exposição.

---

## Resumo

A preparação dos dados e o K-Means estão bons. A limpeza mediu o efeito de cada tratamento, e o modelo foi validado em outro período sem usar informação do futuro.

A entrega precisa mudar em três pontos.

1. Ela trata do churn, quando esta etapa pede os assinantes e os segmentos. Por isso a exploração não descreve os assinantes, e os segmentos aparecem só pela saída e pela renovação.
2. O executivo foi escrito para um revisor técnico, e quem decide na Vitaliza não tira dele uma conclusão.
3. Boa parte da documentação foi escrita pelos agentes e entrou sem revisão. A versão final foi consolidada por um integrante com o agente, sem discussão registrada, e dois integrantes não aparecem com conteúdo próprio.

Para a entrega final, o grupo deve fazer o seguinte.

- Começar pelos assinantes e pelos segmentos, descritos como pessoas, e tratar o churn como leitura deles.
- Escrever um executivo curto, em linguagem de negócio.
- Revisar cada documento com quem não o escreveu e tomar as decisões em grupo.

## Nota

| Bloco | Pontos |
| --- | ---: |
| 1. Formato e organização (até 2,0) | 1,00 |
| 2. Qualidade da entrega (até 3,0) | 2,00 |
| 3. Qualidade da análise de dados e segmentação (até 5,0) | 3,50 |
| **Nota final** | **6,50** |

---

*Avaliação conduzida pelo professor, com apoio de Inteligência Artificial Generativa na organização e na compilação.*
