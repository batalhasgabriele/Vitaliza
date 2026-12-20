# Vitaliza · Evidências da recomendação

## A · Como a proposta mudou

A carteira do case v1 tem 14.753 pagantes em 30/09/2026. A perda de acesso no fim de 60 dias é o evento que o modelo tenta antecipar. Desligar a renovação é um aviso anterior, que muda a ação.

| Data e autoria registrada | Escolha e alternativa | Evidência ou consequência |
|---|---|---|
| 08/12 · Lorena, notebook 16 | Substituir o exercício preliminar pela carteira completa da Vitaliza. | As 12 fontes permitem separar pagantes, gratuitos, renovação e acesso. |
| 12/12 · Gabriele e equipe, ADR 027 | Manter a janela de 84 dias e passar de cinco variáveis para duas no agrupamento. | Após a devolutiva, 916 pessoas sem treino ficam sem preferência observada. Frequência e proporção ao ar livre separam os hábitos, sem usar churn. |
| 13/12 · Igor e Codex, ADR 029 | Comparar regressão, árvores, floresta, boosting e rede neural. Usar XGBoost para ordenar. | Melhor precisão média nas duas janelas. Na fila real de 981 convites, captura 208 perdas de julho contra 194 da logística (anexo H). |
| 13/12 · Proposta técnica, ADR 030 | Testar um push no corte de 20%. Descartar o cupom como oferta inicial. | 15% deixa 24 segundos de revisão. 25% alcança só 34% das perdas. Um envio sem desconto reduz a exposição. |
| 15/12 · Gabriele, registro 7ed04ac | Manter 12 atributos e avaliar texto e imagem à parte. | Na amostra de 12 mapas, a IA empata com pixels. O ganho da extração generativa no classificador ainda não foi medido. |
| 17/12 · Igor e revisão técnica, ADR 033 | Usar exclusivamente o case v1. Comparar A e B pelo mesmo horizonte. | A depende do volume de resgates; B testa um ganho de 2 pontos. |
| 19 e 20/12 · Lorena Sapori, Lorena Ferreira, Igor e Claude, ADR 035 | Separar a aprovação da onda 1 da decisão de escala. Corrigir quatro afirmações do deck. Indoor em 15% como próxima onda. | O Conselho aprova só R$ 1.202. A escala volta à pauta com o resultado somado das ondas. |
| 20/12 · Gabriele e equipe técnica, ADR 036 e ADR 037 | TreeSHAP comportamental na fila, retry no Gemini, calibração Platt OOF (`0,0955 < 0,0987`), UX Onda 2 + What-If e experimento completo Objetivo 5 (extração JSON tipada em 2 rodadas + ablação XGBoost). | 8/8 exemplos vigentes aprovados; extração Gemini de onboarding eleva AUC (`0,650→0,668`) e AP (`+0,020`, IC 95% > 0; `+13` perdas nos `981` por `R$ 0,48`), promovida a candidata #1 da Onda 2 mantendo Onda 1 congelada. |

### Qual decisão precisa de aprovação?

Hoje, só a onda 1 de B, até R$ 1.202, com grupo de controle. A ampliação até R$ 2 mil por mês é uma nova deliberação, com os critérios do anexo G.

Este diário distingue fatos implementados de recomendações. Não atribui aos participantes falas ou votos ausentes dos registros. A revisão cruzada e a autoria de cada integrante ficam registradas no histórico de commits e PRs no Git.

## B · Uso de inteligência artificial

O que foi mantido, alterado ou descartado se refere aos arquivos desta entrega. As quatro primeiras entradas recuperam o registro original de Lorena. As propostas de texto abaixo são sínteses, exceto quando entre aspas.

| Data e ferramenta | Finalidade e proposta | Tratamento na entrega |
|---|---|---|
| 11/11 · Claude Code | Agrupar a base inteira em três perfis com cinco variáveis. | Três perfis mantidos. População e atributos revistos na ADR 027. |
| 12/11 · Claude Code | Rever a projeção de receita anual do material exploratório. | A projeção antiga ficou fora da decisão. Recalculamos margem por canal e meses adicionais. |
| 24/11 · Claude Code | Estruturar seis slides, comparar caminhos e variar a conversão. | Preservamos as perguntas. Refizemos valores e limites exclusivamente com o case v1. |
| 08/12 · Claude Code | Começar sem plataforma e condicionar a expansão ao resultado. | Incorporamos o piloto e acrescentamos uma condição explícita de parada por dano. |
| 13 e 14/12 · Codex | Comparar modelos, investigar a AUC elevada, integrar inferência e redação. | Destacamos a AUC de 0,650 no público acionável. Separação entre prevenção e recuperação no app. |
| 15/12 · Gemini 3.1 Flash-Lite | Classificar textos e imagens em amostra com rótulos humanos. | Em 12 posts houve dez falsos positivos. O ajuste nos mesmos itens não comprova ganho. Extração fora do piloto. |
| 17/12 · Gemini 3.1 Flash-Lite | Gerar duas opções por perfil. Uma tentativa presumiu um percurso “que você planejou”. | Descartamos a tentativa e ajustamos a instrução e o filtro. |
| 20/12 · Claude Code | Simular a banca e revisar deck, anexos, planilha e app. | Corrigimos quatro afirmações, criamos a regra que barra novidades de catálogo não confirmadas (D004 e D006) e o registro da decisão do revisor. |
| 20/12 · Antigravity + Gemini 3.1 Flash-Lite | Auditar código/TreeSHAP, regenerar 4 casos sintéticos e rodar experimento Objetivo 5 (schema JSON tipado `tema/cita_prova/tem_prazo`, 2 rodadas em `n=200` + cache deduplicado de `1.635` strings). | 8/8 mensagens vigentes aprovadas; extração com 100% de consistência (`Kappa=1,0`) e ganho real no XGBoost (`ΔAP +0,020`, IC 95% > 0, custo `R$ 0,60` total). Candidata #1 para Onda 2; revisão humana pendente em `avaliacao_mensagens.csv`. |

### Limites da verificação

O notebook 18 mostra três gráficos e nove células de cálculo. A comparação de extração recupera a saída agregada de 15/12 com 12 itens por fonte. Os textos e mapas de origem permanecem no ambiente restrito. Nenhum dado da carteira foi enviado a serviço externo.

## C · Três decisões da carteira

IDs posicionais da carteira local de 30/09, distintos dos identificadores de origem. As linhas foram reclassificadas com o mesmo XGBoost do aplicativo. O resultado de cada pessoa em novembro não está disponível no recorte.

| Código e perfil | Score e corte de 20% | Conduta |
|---|---|---|
| V05196 · Atleta ao Ar Livre | 25,3% · acima | Mensal com renovação ligada; 13 treinos em agosto e 3 em setembro. Elegível para sorteio. Se tratado, convite para um percurso curto. |
| V03731 · Praticante Indoor Regular | 13,1% · abaixo | Mensal com renovação ligada. Monitorar sem enviar no corte de 20%. Com Indoor em 15% (onda 2), ainda fica fora. |
| V02809 · Hábito Fraco | 0,5% · abaixo | Anual com renovação ligada, fora do vencimento próximo. Não perturbar: contato elevou desligamentos nesse público. |

### Captura da carteira · prévia local sem chamada externa

![Ficha do caso da carteira com prévia gerada por regras](caso_carteira.png)

Para V05196 a cadeia roda até o briefing. Enviar esse briefing ao Gemini exige autorização de tratamento externo; por isso a mensagem é gerada por regras locais. O anexo D mostra a cadeia completa, com geração real, em um perfil fictício equivalente.

## D · Jornada completa de um caso

D001 é um perfil fictício, sem dado pessoal, com o mesmo modelo e o mesmo código do app. Cada etapa abaixo está gravada em exemplos_gemini.json e jornada_d001.json.

| Etapa | D001 |
|---|---|
| 1 · Perfil | Atleta ao Ar Livre. Mensal, paga pela loja, três meses de casa, renovação ligada. |
| 2 · Comportamento | 5 treinos no mês, regularidade de 0,4, duas modalidades, 90% ao ar livre, 15 dias sem treinar, queda de uso. |
| 3 · Score | 36,9% de ordenação (risco calibrado de 22,5% por Platt OOF). Acima do corte de 20% (≡ 11,7% calibrado). |
| 4 · Explicação local (TreeSHAP na fila) | Sinais comportamentais que diferenciam D001 dentro da fila mensal: dias sem treinar (+0,78), treinos/mês (−0,30) e queda de uso (+0,12). Constantes contratuais filtradas da explicação do piloto. |
| 5 · Decisão | Prevenção. Entra no sorteio. Se tratado, convite de rota nova, sem desconto. |
| 6 · Briefing | Persona, risco de 0,37, recém-chegado, várias modalidades, ritmo moderado, três sinais comportamentais, queda de uso, objetivo de treinar ao ar livre em 7 dias, tom direto e energético, push com duas variantes (sem plano nem PII). |
| 7 · Mensagem (Gemini) | A: “Explore novos horizontes: escolha um percurso inédito ao ar livre e coloque seu ritmo em movimento hoje.” B: “Retome seu passo no seu tempo: um desafio curto ao ar livre é a melhor forma de ganhar fôlego e energia.” Ambas aprovadas nos guardrails. |
| 8 · Custo | 626 tokens (1 tentativa), R$ 0,001253 na chamada. Reserva conservadora de R$ 0,002035 por tratado. |
| 9 · Sucesso | Acesso em D+60 contra o controle. Secundários: treino em 7 dias e descadastro. |

![Ficha da demonstração com duas opções geradas pelo Gemini](previa_push.png)

## E · Política de contato para toda a carteira

O efeito médio não classifica indivíduos como persuadíveis, garantidos, perdidos ou prejudicados. Por isso a política decide por público, com a evidência incremental disponível, e só intervém onde há controle.

| Público · pessoas · receita/mês | Evidência incremental | Decisão, gatilho, canal e escala |
|---|---|---|
| Mensal ligado, score ≥ 20% · 1.963 · R$ 70,2 mil | Desafio de agosto: −4,05 pontos de perda de acesso nos mensais ligados; −6,97 acima do corte (exploratório). | Testar B com controle. Gatilho: score recalculado na semana 1. Um push revisado. Indicador: acesso em D+60. Escala só com o Conselho. |
| Mensal ligado, score < 20% · 4.141 · R$ 145,9 mil | Risco médio de 14%. O Indoor perde 69% das saídas abaixo do corte. | Monitorar. Reentra na fila se o score cruzar o corte. Onda 2 testa Indoor em 15% (+661 na fila). |
| Anual ligado, Hábito Fraco · 846 · R$ 18,3 mil | Com contato, 28,3% saíram ou desligaram a renovação, contra 8,6%. Só perda de acesso: 3,5% contra 1,2%. | Não perturbar. Sem push ou e-mail de retenção. Indicador: desligamentos no mês. Reavaliar perto do vencimento. |
| Anual ligado, vence em 60 dias, score ≥ 20% · 12 · R$ 0,3 mil | Sem experimento. Maior valor por renovação. | Monitorar na Onda 1 (incluído nos 9.689 monitorados do Slide 2). Hipótese futura fora do piloto: testar atendimento de CS em amostra (R$ 18/contato, R$ 216). |
| Anual ligado, demais · 5.536 · R$ 119,7 mil | Perda de acesso de 1,27% no controle de agosto. | Monitorar. Conteúdo personalizado sem custo. Alerta se o treino cair. |
| Renovação desligada · 2.255 · R$ 51,1 mil | 94,8% saíram no controle; 94,4% a 94,9% nas ações. | Recuperação voluntária no app, sem desconto automático. Plano B: testar A só no site, com controle. |

Soma: 14.753 pagantes e R$ 405,5 mil por mês. Contagens e receitas em politica_contato.csv.

### Convite por perfil

Atleta ao Ar Livre: rota nova, tom direto. Praticante Indoor Regular: sessão curta em casa, tom prático. Hábito Fraco: poucos minutos, tom acolhedor. O tom vem do briefing (BRIEFING_POR_PERFIL) e entra no prompt do Gemini.

## F · Como operar e medir

### Briefing de sete campos

| Campo | Como o aplicativo decide |
|---|---|
| 1 · Público | Perfil, plano e estágio da relação. Só mensais com renovação ligada e score a partir de 20% entram no piloto. |
| 2 · Risco | Score arredondado, três sinais de maior contribuição e indicação de queda de uso. O texto não expõe esses sinais. |
| 3 · Objetivo | Voltar ao treino em sete dias. Confirmar retenção de acesso em D+60 desde o sorteio. |
| 4 · Convite | Novo percurso para o perfil externo, sessão curta em casa para indoor e poucos minutos de movimento para hábito fraco. |
| 5 · Tom | Esportivo, prático ou acolhedor. Ajustado à jornada, à variedade de modalidades e ao ritmo recente. |
| 6 · Canal | Duas alternativas de até 120 caracteres. O CRM revisa e escolhe uma. Um único push sem desconto. |
| 7 · Restrições | Sem nomes, códigos, localização, promessa, oferta, saúde ou novidade de catálogo não confirmada. O app não dispara campanhas. |

### Qualidade das mensagens

As 12 mensagens salvas de seis chamadas passaram pela pré-avaliação automática (avaliacao_mensagens.csv): todas as 8 mensagens vigentes da demo (4 chamadas em 20/12 após endurecimento do prompt e filtro de sinais) passaram nos guardrails na 1ª tentativa; 1 mensagem histórica de 17/12 (D004 A) segue barrada como prova da regra de catálogo. Custo de R$ 0,0073 nas seis chamadas, R$ 0,00066 por mensagem utilizável. Antes da onda 1, dois revisores pontuam a amostra em aderência ao perfil, coerência com o comportamento, ausência de invenção, tom, aprovação sem edição e segundos de revisão. O app grava a decisão do revisor, o tempo e o custo acumulado da sessão. Os 44 segundos são capacidade, não medição.

### Comparar quem foi sorteado, mesmo sem abertura

Sortear dentro de cada perfil, excluir quem não permite contato antes do sorteio e reservar o controle sem convite. Comparar a proporção com acesso no fim de D+60 nos dois grupos originais. A taxa de leitura não substitui esse indicador.

## G · A conta que decide a expansão

### A onda 1 não confirma o ganho; ela valida a operação

O equilíbrio de 1,294 ponto é menor que o efeito detectável numa onda, de 4,81 pontos (taxa de 17,54%, alfa bilateral de 5%, poder de 80%). Somar ondas reduz esse limite.

| Ondas somadas | Pessoas por braço | Efeito detectável |
|---|---|---|
| 1 | 981 | 4,81 pontos |
| 3 | 2.943 | 2,78 pontos |
| 6 | 5.886 | 1,96 ponto |

Provar que o ganho supera o equilíbrio, com 2 pontos verdadeiros, exigiria cerca de 45 mil por braço, mais que a carteira. Por isso a regra de escala combina evidência e economia.

| Momento | Critério e decisão |
|---|---|
| Semana 2 | Parar se descadastros ou renovações desligadas superarem o controle em 1 ponto, ou se uma mensagem barrada chegar ao envio. |
| D+60 da onda 1 | Validar entrega, custo real, tempo de revisão e sinal. Encerrar se o teto do intervalo ficar abaixo do equilíbrio. |
| Cerca de seis ondas | Levar ao Conselho a escala até R$ 2 mil por mês se o piso do IC de 95% ficar acima de zero, a estimativa superar 1,294 ponto, a permanência em D+90 se confirmar e não houver dano. |

### Quando A seria melhor

A usa a margem do site (R$ 34,65), R$ 600 de operação e R$ 35,91 por cupom. Com metade dos resgates evitando saída, cada resgate vale R$ 16,06.

| Resgates por onda | Saldo de A · 50% adicionais | Saldo de A · 100% adicionais |
|---|---|---|
| 10 | −R$ 439 | +R$ 80 |
| 38 | +R$ 10 (empate) | +R$ 1.985 |
| 79 | +R$ 669 (supera B, +R$ 656) | +R$ 4.774 |

Com 25% de adicionalidade, A nunca se paga. Trocaríamos B por A se um teste no site mostrar 79 resgates ou mais por onda com metade adicionais. Fonte: aba Caminho_A_vs_B e sensibilidade_caminho_a.csv.

### Fontes e contas

Margem mensal da fila de R$ 35,77 após taxas, menos R$ 4,20 de serviço. Três meses adicionais valem R$ 94,72 por retido; um mês dá −R$ 583 e dois, +R$ 37. O CAC de R$ 118 é referência, sem somá-lo ao benefício. Gemini 3.1 Flash-Lite: US$ 0,25 por milhão de tokens de entrada e US$ 1,50 de saída, câmbio de R$ 5,50. [Tarifa do provedor](https://aistudio.google.com/docs/pricing#gemini-3.1-flash-lite).

## H · O que o modelo sustenta

### Por que XGBoost, se a logística fica perto

| Julho, mensais ligados | AUC | AP | Perdas no Top 300 | Perdas nos 981 da fila |
|---|---|---|---|---|
| XGBoost do app | 0,650 | 0,198 | 76 | 208 |
| Random Forest | 0,648 | 0,189 | 74 | 205 |
| HistGradientBoosting | 0,646 | 0,196 | 80 | 200 |
| Regressão logística | 0,644 | 0,193 | 81 | 194 |

A logística vence no Top 300, mas a fila real tem 981 convites. Nela, o XGBoost encontra 14 perdas a mais. Se o efeito for proporcional ao risco, a diferença vale cerca de R$ 150 por onda. A vantagem é pequena: a logística fica como desafiante e contingência interpretável (modelos_capacidade.csv).

### Calibração Platt e regularização

A AUC cai de 0,923 para 0,650 porque plano e renovação desligada explicam a maior parte da saída; no público acionável restam sinais de uso. No modelo bruto, o score médio de julho foi 18,65% contra 11,11% observado (Brier 0,1024 vs. 0,0987 constante). Aplicando calibração Platt monotônica fora do treino de mar+mai (avaliada em 5 folds OOF em julho), a média calibrada converge a 11,11% e o Brier cai para 0,0955, vencendo a constante sem alterar a ordenação nem a fila de 1.963 (corte 20% bruto ≡ 11,7% calibrado). O comparativo de regularização (regularizacao_xgb.csv) mostra que profundidade 3 com L2=5 reduz o gap treino–teste de +5,9 p.p. para +1,0 p.p. (AUC 0,653; Top-300 de 76 para 82), ficando registrado como desafiante para a validação de 29/11. A conta financeira usa sempre a taxa observada.

### Julho foi reutilizado e agosto teve campanha

Julho escolheu modelo e corte. Restrito ao controle de agosto, sem intervenção: AUC de 0,636, precisão de 19,6% e recall de 47,8% (1.371 pessoas). Validação independente só com dados após 29/11.

### Valor empírico da extração via IA generativa (Objetivo 5)

Executamos o protocolo completo da Aula 5 em onboarding (`src/experimento_extracao_aula5.py`, schema JSON tipado `tema/cita_prova/tem_prazo`, 0 PII): em `n = 200` respostas úteis (2 rodadas), a consistência foi de 100% (`Kappa = 1,00`). Na ablação temporal Mar+Mai → Jul (`5.509` mensais ligados, 100% cobertos com cache deduplicado de `1.635` strings por `R$ 0,48`), `performance` (`16,8%`), `estetica` (`15,8%`), `cita_prova` (`18,5%`) e `tem_prazo` (`17,0%`) saem ~2× mais que `saude`/`mente` (`7,7%`), elevando a AUC de `0,650` para `0,668`, a AP em `+0,020` (IC 95% `[+0,0086; +0,0329]`) e capturando `+13` perdas na fila de `981` (~`+R$ 140/onda` hipotéticos vs. `R$ 0,48`–`4,28` de API). Os ganhos anteriores de `A2`, `post` e `suporte` seguem atribuídos a regras; mantemos o modelo de 12 atributos congelado na Onda 1 para evitar viés de seleção em julho e promovemos a extração tipada como candidata #1 da Onda 2. Pontuar os `14.753` pagantes leva `0,02 segundo`.
