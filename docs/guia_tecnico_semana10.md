# Guia de leitura técnica · Semana 10 · Aplicativo Web Preditivo-Generativo

**G09** · Antonio Stocche, Gabriele Batalha, Igor Oliveira, Lorena Ferreira e Lorena Sapori · **Case** Vitaliza v1 · **Corte** 30/09/2026 · **Rascunho** redigido com apoio de IA (Claude) em 19/12/2026. Revisar antes da entrega.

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
| Troca entre precisão e recall | Notebook 18, bloco 2 · `cortes.csv` · `economia_cortes.csv` | Em julho, o corte de 20% teve precisão de 17,5% e recall de 53,4%. Com 15%, o recall sobe para 76,8%, mas sobram só 24 s de revisão por texto. Um falso negativo custa cerca de R$ 94,72 de margem em três meses e um convite custa cerca de R$ 1,23: por isso o corte é baixo |
| Importância das variáveis | Notebook 18 · `shap.csv` · `shap_piloto_limpo.csv` | TreeSHAP: plano mensal, renovação desligada perto do vencimento e tempo de casa lideram |
| Análise de erros | Notebook 18, blocos 4 e 6 · `erros_perfil.csv` · `erros_plano.csv` | O modelo pega 66% das saídas do Atleta ao Ar Livre e 31% das do Praticante Indoor Regular; 152 das 285 perdas fora da lista são indoor. O deck propõe testar um corte menor para esse perfil |
| Texto e imagem via IA generativa contra rotulagem manual e pixels | Notebook 18, bloco 5 · `validacao_extracao_ia.csv` · `ic_a2_vs_a0.csv` | Amostra de 48 itens. O ganho de AP com as variáveis extraídas fica em +0,007 e +0,011, com intervalos que cruzam zero. Por isso o modelo final não depende dessas variáveis |

**Leitura crítica.** A AUC de 0,65 é modesta. O modelo serve para ordenar a fila, não para garantir quem sai. É por isso que a proposta mede o efeito com um grupo de controle, em vez de assumir conversão.

## 2. Integração preditivo-generativa (40%)

| O que a rubrica pede | Onde está | O que mostra |
|---|---|---|
| O app consome o output do modelo | `app/app.py` · `app/motor.py` | Score calculado na hora para cada assinante, com o corte escolhido |
| O prompt incorpora segmento, score e variáveis | `app/gemini.py`, `montar_contexto` | Briefing com persona, risco, plano, estágio da jornada, variedade, ritmo recente, sinais, queda de uso, objetivo, tom e formato |
| Personalização por segmento | `app/gemini.py`, `BRIEFING_POR_PERFIL` | Tom e tema mudam por perfil: direto e energético (Atleta), prático e encorajador (Indoor), acolhedor e sem cobrança (Hábito Fraco). É o mesmo tom citado no slide 2 do deck |
| Engenharia de prompt e guarda-corpos | `app/gemini.py`, `validar_mensagens` · `tests/test_gemini_guardrails.py` | Duas variantes de até 120 caracteres. Regex bloqueia menções a score, plano, renovação, cancelamento, desconto e promessas. Há prévia local por regras se a API falhar |
| Custo de IA | `calcular_custo_brl` · `exemplos_gemini.json` · `validacao_gemini_1712.json` | Tokens medidos por chamada. Reserva de R$ 0,002 por tratado (R$ 2 por onda), descontada do orçamento de R$ 40 mil |

**Limite declarado.** Para não enviar dados da carteira a um serviço externo, a captura do Gemini usa o perfil fictício D001. O caso da carteira (V05196) usa a mensagem local por regras.

## 3. Adequação ao problema (20%)

| O que a rubrica pede | Onde está |
|---|---|
| Interface navegável por usuário não técnico | `app/app.py` (Streamlit): uma tela de decisão e um modo de demonstração com respostas salvas. Manual em `notebooks/17_app_local.md` |
| Código organizado e documentado | `app/` separa interface, motor, Gemini, API e revisão. As decisões estão em `decisoes/028` a `034` |
| Viabilidade corporativa | API opcional (`app/api.py`) com coleção Postman. Os testes ficam em `tests/` (48 funções de teste nos arquivos atuais; o plano registra 61 casos executados). O pacote de entrega exclui a carteira e os segredos |
| Ferramenta | O guia sugere Marimo e permite outra escolha. O grupo usou Streamlit (ADR 028) |

## 4. Como rodar

1. Python 3.13 e as dependências de `requirements.txt`.
2. `python -m streamlit run app/app.py` e abrir `http://localhost:8501`. Sem chave do Gemini, o app usa as respostas salvas.
3. Para reproduzir as métricas, seguir `notebooks/21_fechamento_semana10_v1.md`.

## Pendências antes de entregar

- [ ] Confirmar qual `modelo.joblib` é o oficial: o hash local difere do registrado em `exemplos_gemini.json`.
- [ ] Conferir as métricas desta página no notebook 18 executado na máquina de preparação.
- [ ] Revisão por um integrante da trilha de Tecnologia.
