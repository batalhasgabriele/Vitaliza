# Notas do deck do Conselho · Semana 10

Detalhes que saíram dos slides na versão enxuta de 19/12/2026. Servem para o anexo do deck, para o ensaio e para responder perguntas. Todos os números são do case v1 e foram conferidos nas fontes indicadas. O deck é `src/conselho_v1.html`.

## Slide 1 · Convidar a treinar antes do cancelamento

- **O assinante da abertura (V05196):** Atleta ao Ar Livre, plano mensal, paga pela loja de aplicativos, renovação ligada. Treinou 13 vezes em agosto e 3 em setembro; o último treino foi três dias antes do fim do mês. Score de 25,3%: entra no sorteio. O que mudou foi a frequência, não o vínculo.
- **Receita perdida:** 6,6% × R$ 405,5 mil de receita líquida mensal ≈ R$ 26,8 mil por mês, na base atual (cerca de 970 saídas por mês).
- **Quem já desligou a renovação não reage a ação nenhuma:** em agosto, 94,8% saíram no controle e de 94,4% a 94,9% nas ações (notebook 16).
- **Abril:** 1.158 saídas nos registros e 1.154 no enunciado. A diferença segue em aberto e não muda a recomendação.
- **Escala (deliberação futura, não pedida hoje):** a fila inteira (1.963) custaria cerca de R$ 1,9 mil por onda: 8 h de operação + 1.963 × 44 s de revisão ≈ 32 h × R$ 60, mais cerca de R$ 4 de IA. Isso equivale a 5% do orçamento de R$ 40 mil. Com 2 pontos de ganho, sobrariam cerca de R$ 1,8 mil por onda em três meses. O teto de R$ 2 mil por mês é premissa do grupo.

## Slide 2 · Cada perfil pede um convite diferente

| | Atleta ao Ar Livre | Praticante Indoor Regular | Hábito Fraco |
|---|---|---|---|
| Pagantes | 6.928 (47%) | 5.253 (36%) | 2.572 (17%) |
| Receita líquida mensal | R$ 197 mil | R$ 151 mil | R$ 57 mil |
| Modalidade principal | corrida, 64% | HIIT, 38% | sem treino, 36% |
| Treinos por mês (mediana) | 10,5 | 9,8 | 0,4 |
| Plano anual | 50% | 49% | 95% |
| Renovação desligada | 4,9% | 5,9% | 62,4% |
| Saída em 60 dias, mensalistas de julho | 12,2% (369 de 3.015) | 9,3% (220 de 2.371) | 18,7% (23 de 123) |
| Fatia das 612 saídas de julho | 60% | 36% | 4% |
| Saídas que o modelo identifica (recall) | 66% | 31% | 74% |
| Elegíveis no teste | 1.454 | 434 | 75 |
| Hipótese do convite | o percurso de sempre perdeu a graça | difícil encaixar o treino na agenda | recomeçar parece difícil |
| Tom no app (`app/gemini.py`) | direto e energético | prático e encorajador | acolhedor, sem cobrança |

- **O que não separa os perfis:** idade (mediana de 47 anos), canal de pagamento, aquisição, região, relógio e tempo de casa (V de Cramér ≤ 0,04; Eta² da idade 0,0004). O que separa é o jeito de treinar: modalidade (V = 0,76), renovação desligada (0,60) e plano (0,35). Fonte: `poder_discriminacao_variaveis_externas.csv`.
- **Por que só 75 do Hábito Fraco no teste:** 95% estão no anual e 62% já desligaram a renovação. O grupo tem a maior taxa de saída, mas só 4% das saídas dos mensalistas.
- **Decisões para toda a carteira:** Intervir 1.963 (R$ 70 mil/mês) · Monitorar 9.689 (R$ 266 mil) · Não perturbe 846 anuais com renovação ligada no Hábito Fraco (R$ 18 mil) · Deixar ir 2.255 com renovação desligada (R$ 51 mil). Soma: 14.753 e R$ 405,5 mil.
- **Desde o Artefato 1:** as contagens eram 6.797 / 5.109 / 2.847. "Treino em Casa Guiado" virou "Praticante Indoor Regular" (ADR 025), e os 916 sem treino passaram ao Hábito Fraco (ADR 027), em vez de contar como indoor.

## Slide 3 · B se paga com 1,3 ponto; A precisa de 38 resgates

- **Equilíbrio de B:** R$ 1.202 ÷ (981 × R$ 94,72) = 1,294 ponto.
- **A:** custo de R$ 959 (R$ 600 de operação + 10 cupons de R$ 35,91). Usa a margem de quem paga pelo site (R$ 34,65/mês, sem a taxa da loja). Com 5 saídas evitadas em 10 resgates, o saldo é −R$ 439. Revisão de 20/12: a conclusão depende do volume. Com metade dos resgates adicionais, cada resgate vale R$ 16,06; A empata com 38 resgates e supera o saldo de B (+R$ 656) a partir de 79. Com 25% adicionais, A nunca se paga. Planilha, aba Caminho_A_vs_B, linhas 20 a 29. Trocaríamos B por A se um teste no site, com controle, mostrar 79 resgates ou mais por onda. Por que −R$ 439 e não −R$ 485: ver `docs/aprovacoes_envio_semana10.md`, seção 3.
- **B:** custo de R$ 1.202 (R$ 1.200 de equipe + R$ 2 de IA). Saldo de +R$ 656 com 2 pontos e −R$ 1.202 sem ganho. 981 recebem o convite e 982 ficam como controle.
- **De 4 a 7 pontos:** o desafio de agosto reduziu a saída em 4,05 pontos nos mensais com renovação ligada e em 7,0 na faixa de score ≥ 20% (`uplift_xgb.csv`).
- **A melhor objeção:** na mesma faixa, o cupom reduziu a saída em 8,6 pontos, mais que o desafio. Mas, pago a todos, o cupom só se pagaria com cerca de 38 pontos em três meses (R$ 35,91 ÷ R$ 94,72).
- **Strava:** lançou o Athlete Intelligence (2024) e anunciou a compra do Runna (2025), segundo o enunciado v1. B disputa a personalização; um desconto o Strava pode igualar.
- **Poder estatístico:** com 981 × 982 e 17,5% de saída, uma onda só detecta efeitos a partir de cerca de 4,8 pontos (poder de 80%, alfa de 5%). Confirmar 2 pontos exige cerca de 5.700 por braço, perto de seis ondas.
- A e B foram definidos pelo grupo com o case v1; o enunciado não define esses caminhos.

## Slide 4 · Começamos em 20%, entre quem ainda renova

- Acima de 40% de risco, 705 dos 866 pagantes já desligaram a renovação. Recalculado com o `modelo.joblib` local; confirmar com o modelo oficial.
- **Custo de cada erro:** um convite custa cerca de R$ 1,23 (R$ 1.202 ÷ 981). Com 2 pontos de ganho incremental, cada convidado devolve R$ 1,89 de margem esperada (0,02 × R$ 94,72). A antiga razão de "77 vezes" comparava a margem inteira de quem sai com o custo do convite, como se todo convite retivesse; foi retirada em 20/12.
- **Indoor em 15% (onda 2):** recall geral de 53,4% para 64,1% e indoor de 30,9% para 60,5% (+65 saídas de julho identificadas); precisão de 17,5% para 15,6%; fila de 1.963 para 2.624, 1.312 tratados e 33 s por revisão (`corte_por_perfil.csv`). Saídas identificadas não são retenções: o ganho ainda precisa de controle.
- **Julho, corte de 20%:** 327 saídas identificadas de 612, 1.537 falsos positivos e 285 falsos negativos. Recall de 53,4% e precisão de 17,5% (notebook 18, bloco 2; `cortes.csv`).
- **Tempo de revisão:** 12 h ÷ convites (24 s a 15%, 44 s a 20%, 84 s a 25%). A 20%, ainda se identificam 119 saídas a mais do que a 25%.
- **Cronograma completo:** semana 1, atualizar a lista, verificar permissões e sortear por perfil; semana 2, decisão de seguir ou parar por dano; semanas 3 a 8, comparar treinos, conferir custos e investigar quem saiu fora da lista; semana 10, decisão de nova onda, ampliação ou encerramento.

## Slide 5 · Treze pessoas por mais três meses pagam o teste

- R$ 31,57 = receita líquida média da fila (R$ 35,77) − custo de servir (R$ 4,20).
- Com 2 pontos, cerca de 20 assinantes a mais (981 × 2%). Em três meses, a receita após taxas chega a R$ 2.106 e a margem a R$ 1.858.
- Payback de 1,94 mês. Com um mês extra, o saldo é −R$ 583; com dois, +R$ 37.
- Os 4,05 pontos vêm do desafio de agosto, em 51 dias, em todos os mensalistas que renovavam (na faixa de 20%, 7,0). O efeito do novo convite ainda será testado.
- O teste usa 3% dos R$ 40 mil mensais.

## Slide 6 · Paramos o teste se o convite causar dano

- **Anuais pouco ativos:** com o desafio de agosto, 28,3% saíram **ou** desligaram a renovação, contra 8,6% sem contato. Só perda de acesso: 3,54% contra 1,23% (diferença de 2,3 pontos, não significativa após Holm).
- **Impacto de cada risco:**
  - incomodar: até R$ 18 mil, se o efeito dos anuais se repetisse (19,7 pontos × 981 × R$ 94,72);
  - deixar alguém de fora: R$ 27 mil de margem nas 285 saídas de julho; 152 delas eram indoor;
  - IA prometer uma oferta: R$ 35,91 por desconto prometido;
  - inconclusivo: R$ 1.202 por onda.
- **Probabilidades** (avaliação do grupo): incomodar é baixa, porque o desafio de agosto reduziu a saída nos mensais; deixar alguém de fora é certa, porque já acontece; a IA prometer uma oferta é baixa, por causa das regras no app e da revisão humana; inconclusivo é alta, porque o efeito esperado (2 pontos) está abaixo do detectável numa onda (4,8).
- **Critério de ampliação (nova deliberação do Conselho):** somadas cerca de seis ondas (5.886 por braço, efeito detectável de 1,96 ponto), piso do IC de 95% acima de zero, estimativa acima de 1,294 ponto, permanência confirmada em D+90 e nenhum dano. Exigir que o piso supere 1,294 ponto pediria cerca de 45 mil por braço, mais que a carteira. Encerrar se o teto ficar abaixo de 1,294.
- **Plano B:** testar A só no site, com grupo de controle na própria tela, antes de conceder cupom (ADR 033).
- **Premissa mais frágil:** o ganho de 2 pontos. Abaixo de 1,294 ponto, B não se paga.
