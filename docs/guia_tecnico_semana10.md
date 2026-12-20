# Guia de leitura técnica · Semana 10 · Aplicativo Web Preditivo-Generativo

**G09** · Antonio Stocche, Gabriele Batalha, Igor Oliveira, Lorena Ferreira e Lorena Sapori · **Case** Vitaliza v1 · **Corte** 30/09/2026 · **Rascunho** redigido com apoio de IA (Claude) em 19/12/2026 e revisado em 20/12. Revisar antes da entrega.

Este guia leva o professor de Tecnologia direto à evidência de cada critério da rubrica. O deck do Conselho (`src/conselho_v1.html`) é o artefato de Negócios. Ele usa os mesmos números, em linguagem executiva.

## Em 30 segundos

- **Pergunta:** quem, entre os 14.753 pagantes, vai perder o acesso até 29/11/2026, e que convite de treino faz sentido para essa pessoa.
- **Modelo:** XGBoost com 12 atributos de comportamento e assinatura, treinado em cortes de março e maio e avaliado em julho, sem informação do futuro.
- **Integração:** o app calcula o score, junta perfil, risco e sinais num briefing de sete campos e pede ao Gemini duas notificações. Regras no código bloqueiam promessas e menções a score, plano ou cancelamento. Uma pessoa revisa cada texto.
- **Decisão de negócio:** corte de 20% em mensais com renovação ligada, 1.963 elegíveis, teste com 981 tratados e 982 controles.

## 1. Modelo preditivo de churn (40%)

| O que a rubrica pede | Onde está | O que mostra |
|---|---|---|
| Classificação supervisionada, da regressão logística ao boosting | Notebook 18, bloco 4B · `saidas/semana10/escada_modelos_treino_teste.csv` | Escada de sete modelos: logística, árvore rasa, árvore sem limite, Random Forest, HistGradientBoosting e XGBoost com e sem early stopping. A árvore sem limite tem AUC 1,00 no treino e 0,53 no teste, o que ilustra o overfitting |
| Métricas reportadas | Notebook 18, bloco 2 · `diagnostico.csv` · `curva_pr.csv` | Modelo do app (março + maio): AUC 0,650 e AP 0,198 nos 5.509 mensalistas que renovavam em julho, com perda observada de 11,1% (612 saídas). A calibração foi comparada com Platt e isotônica |
| Troca entre precisão e recall | Notebook 18, bloco 2 · `cortes.csv` · `economia_cortes.csv` | Em julho, o corte de 20% teve precisão de 17,5% e recall de 53,4%. Com 15%, o recall sobe para 76,8%, mas sobram só 24 s de revisão por texto. Um convite custa cerca de R$ 1,23; com 2 pontos de ganho incremental, cada convidado devolve R$ 1,89 de margem esperada (0,02 × R$ 94,72). O falso negativo só custa a margem se o convite fosse capaz de reter a pessoa. Por isso o corte desce até o limite da revisão humana. Corte por perfil em `corte_por_perfil.csv`: Indoor em 15% sobe o recall geral de 53,4% para 64,1%, com fila de 2.624 e 33 s por revisão |
| Importância das variáveis | Notebook 18 · `shap.csv` · `shap_piloto_limpo.csv` | TreeSHAP: plano mensal, renovação desligada perto do vencimento e tempo de casa lideram |
| Análise de erros | Notebook 18, blocos 4 e 6 · `erros_perfil.csv` · `erros_plano.csv` | O modelo pega 66% das saídas do Atleta ao Ar Livre e 31% das do Praticante Indoor Regular; 152 das 285 perdas fora da lista são indoor. O deck propõe testar Indoor em 15% na onda 2 |
| Escolha do modelo na operação real | `src/analises_nota10.py` · `modelos_capacidade.csv` | Na fila de 981 convites de julho, o XGBoost encontra 208 perdas, a Random Forest 205 e a logística 194. A logística vence no Top 300 (81 contra 76). A vantagem é pequena; a logística fica como desafiante interpretável |
| Calibração e independência do teste | `operacao_escala.json` | Score médio de 18,65% contra 11,11% observado; Brier 0,1024 contra 0,0987 de uma previsão constante. A ordem por faixa se mantém (3,8% a 31,6%). O score ordena; a conta financeira usa a taxa observada. Restrito ao controle da campanha de agosto, AUC de 0,636, precisão de 19,6% e recall de 47,8% |
| Texto e imagem via IA generativa contra rotulagem manual e pixels | Notebook 18, bloco 5 · `validacao_extracao_ia.csv` | Amostra de 48 itens, 12 por fonte. Acerto da IA: 100% em onboarding e suporte, 91,7% em mapas e 16,7% em posts (regras: 83% a 92%). Custo de extração pela carteira de R$ 0,84 a R$ 22,90. **O ganho preditivo da extração generativa não foi medido**: o Gemini não entrou no classificador |
| Atributos extras por regras (não é IA generativa) | `ic_a2_vs_a0.csv` · `ablacao.csv` | A2 soma oito atributos de dados estruturados e regras (onboarding, amizades, posts, tickets, falhas de pagamento): +0,007 e +0,011 de AP, intervalos cruzando zero. `XGBoost + post` e `+ suporte` usam expressões regulares. Não atribuir esses ganhos ao Gemini |

**Leitura crítica.** A AUC cai de 0,923 (todos os pagantes) para 0,650 no público acionável, porque plano e renovação desligada explicam a maior parte da saída. O modelo serve para ordenar a fila, não para garantir quem sai. Julho escolheu modelo e corte, e o desfecho atravessa a campanha de agosto: a validação independente depende de dados após 29/11. Próximo passo para texto e imagem: 200 itens, duas rodadas de extração, rótulo humano e comparação temporal com e sem os atributos extraídos.

## 2. Integração preditivo-generativa (40%)

| O que a rubrica pede | Onde está | O que mostra |
|---|---|---|
| O app consome o output do modelo | `app/app.py` · `app/motor.py` | Score calculado na hora para cada assinante, com o corte escolhido |
| O prompt incorpora segmento, score e variáveis | `app/gemini.py`, `montar_contexto` | Briefing com persona, risco, plano, estágio da jornada, variedade, ritmo recente, sinais, queda de uso, objetivo, tom e formato |
| Personalização por segmento | `app/gemini.py`, `BRIEFING_POR_PERFIL` | Tom e tema mudam por perfil: direto e energético (Atleta), prático e encorajador (Indoor), acolhedor e sem cobrança (Hábito Fraco). É o mesmo tom citado no slide 2 do deck |
| Engenharia de prompt e guarda-corpos | `app/gemini.py`, `validar_mensagens`, `sinalizar` · `tests/test_gemini_guardrails.py` | Duas variantes de até 120 caracteres. Regex bloqueia menções a score, plano, renovação, cancelamento, desconto, promessas e, desde 20/12, novidades de catálogo não confirmadas (o caso de D004 e D006). Há prévia local por regras se a API falhar |
| Qualidade das mensagens | `src/avaliar_mensagens.py` · `avaliacao_mensagens.csv` · `docs/protocolo_avaliacao_mensagens.md` | 12 mensagens salvas de seis chamadas: 9 utilizáveis, 3 barradas (25%); R$ 0,00075 por mensagem utilizável. Colunas para dois revisores humanos. O app grava a decisão do revisor e os segundos de revisão |
| Jornada ponta a ponta | Anexo D · `jornada_d001.json` | D001: perfil → comportamento → score 36,9% → TreeSHAP (mensal +1,20, dias sem treinar +0,78) → prevenção → briefing → mensagem → R$ 0,0011 → acesso em D+60 |
| Custo de IA | `calcular_custo_brl` · `exemplos_gemini.json` · `validacao_gemini_1712.json` | Tokens medidos por chamada. Reserva de R$ 0,002 por tratado (R$ 2 por onda), descontada do orçamento de R$ 40 mil |

**Limite declarado.** Para não enviar dados da carteira a um serviço externo, a captura do Gemini usa o perfil fictício D001. O caso da carteira (V05196) usa a mensagem local por regras.

## 3. Adequação ao problema (20%)

| O que a rubrica pede | Onde está |
|---|---|
| Interface navegável por usuário não técnico | `app/app.py` (Streamlit): uma tela de decisão e um modo de demonstração com respostas salvas. Manual em `notebooks/17_app_local.md` |
| Código organizado e documentado | `app/` separa interface, motor, Gemini, API e revisão. As decisões estão em `decisoes/028` a `035` |
| Operação em escala | `notebooks/23_melhorias_nota10.md`: pontuar 14.753 pagantes leva 0,04 s; monitoramento semanal de calibração e deriva; custo acumulado de IA contra o teto de R$ 40 mil; histórico de decisões do revisor |
| Viabilidade corporativa | API opcional (`app/api.py`) com coleção Postman. Os testes ficam em `tests/` (65 casos passando em 20/12). O pacote de entrega exclui a carteira e os segredos |
| Ferramenta | O guia sugere Marimo e permite outra escolha. O grupo usou Streamlit (ADR 028) |

## 4. Como rodar

1. Python 3.13 e as dependências de `requirements.txt`.
2. `python -m streamlit run app/app.py` e abrir `http://localhost:8501`. Sem chave do Gemini, o app usa as respostas salvas.
3. Para reproduzir as métricas, seguir `notebooks/21_fechamento_semana10_v1.md`.

## Pendências antes de entregar

- [x] Modelo oficial: o hash de `modelo.joblib` desta máquina (`b5a83204…`) coincide com `exemplos_gemini.json` em 20/12; 705 de 866 reconfirmado.
- [ ] Conferir as métricas desta página no notebook 18 executado na máquina de preparação.
- [ ] Revisão por um integrante da trilha de Tecnologia.
