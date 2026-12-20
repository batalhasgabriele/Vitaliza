# Guia de leitura técnica · Semana 10 · Aplicativo Web Preditivo-Generativo

**G09** · Antonio Stocche, Gabriele Batalha, Igor Oliveira, Lorena Ferreira e Lorena Sapori · **Case** Vitaliza v1 · **Corte** 30/09/2026 · **Atualizado em** 20/12/2026

Este guia direciona a avaliação de Tecnologia diretamente às evidências de cada critério da rubrica. O deck do Conselho ([src/conselho_v1.html](../src/conselho_v1.html)) é o artefato de Negócios e utiliza exatamente os mesmos números em linguagem executiva.

## Em 30 segundos

- **Pergunta:** quem, entre os `14.753` pagantes ativos em `30/09/2026`, tem maior risco de perder acesso até `29/11/2026`, e que convite personalizado de treino faz sentido para essa pessoa?
- **Modelo:** XGBoost congelado com 12 atributos de comportamento e contrato, treinado nos cortes de março e maio e avaliado em julho sem vazamento temporal, acrescido de **calibração Platt monotônica fora do treino** (`Brier OOF = 0,0955` vs. `0,0987` constante) sem alterar a ordenação.
- **Integração:** [app/motor.py](../app/motor.py) calcula score de ordenação, risco calibrado e os **3 sinais comportamentais TreeSHAP** na fila (sem constantes contratuais); [app/gemini.py](../app/gemini.py) monta o briefing de 7 campos sem PII nem plano e chama o Gemini 3.1 Flash-Lite com `responseSchema`, 6 guardrails programáticos e **1 retry automático** com contabilidade total de tokens.
- **Decisão de negócio:** corte uniforme de `20%` na Onda 1 (`1.963` mensais com renovação ligada, `981` tratados × `982` controles; custo `R$ 1.202`; saldo `+R$ 656,46` a `+2 p.p.` em 3 meses), com política `Onda 2: Indoor em 15%` disponível no app para simulação.

## 1. Modelo preditivo de churn (40%)

| O que a rubrica pede | Onde está | O que mostra |
| :--- | :--- | :--- |
| Classificação supervisionada (logística → árvores → bagging/boosting → MLP) | [18_semana10.ipynb](../notebooks/18_semana10.ipynb) (Bloco 4B) · `escada_modelos_treino_teste.csv` | Escada de 8 modelos com diagnóstico Treino × Teste: árvore sem limite expõe overfitting (`AUC 1,000 → 0,529`, gap `+0,471`); XGBoost e Random Forest estabilizam o ganho |
| Métricas reportadas | Notebook 18 (Bloco 2) · `diagnostico.csv` · `curva_pr.csv` | Modelo do app (março + maio): `AUC 0,650` e `AP 0,198` nos `5.509` mensais ligados em julho (`612` perdas, `11,11%`), separando honestamente da AUC global inflada por renovação desligada (`0,923`) |
| Calibração e regularização | Notebook 18 (Bloco 7) · `operacao_escala.json` · `regularizacao_xgb.csv` | Calibração Platt monotônica (OOF 5-fold em julho) corrige a superestimação (`18,65% → 11,11%`) e derruba o Brier de `0,1024` para **`0,0955`**, vencendo a previsão constante (`0,0987`). Regularização (`depth=3, mcw=20, L2=5`) corta o gap treino–teste de `+5,9 p.p.` para `+1,0 p.p.` (`AUC 0,653`; `Top-300: 82`), registrada como desafiante para 29/11 |
| Trade-off Precisão × Recall e capacidade real | Notebook 18 (Blocos 2 e 7) · `cortes.csv` · `economia_cortes.csv` · `modelos_capacidade.csv` · `corte_por_perfil.csv` | No corte `20%`, precisão `17,5%` e recall `53,4%` (`44 s/msg` em 12h de revisão). Na fila real de `981` convites, XGBoost captura `208` perdas contra `194` da logística (`+R$ 150/onda` hipotéticos). Onda 2 (`Indoor em 15%`) eleva o recall geral para `64,1%` (`Indoor: 30,9% → 60,5%`, fila `2.624`, `33 s/msg`) |
| Importância de variáveis (TreeSHAP) | Notebook 18 (Blocos 4 e 4B) · `shap.csv` · `shap_piloto_limpo.csv` | Decomposição separa o deslocamento constante (`Plano mensal`) do que de fato ordena a fila: `tempo_casa_meses`, `dias_sem_treinar`, `pct_ar_livre` e `treinos_mes` |
| Análise de erros e controle de agosto | Notebook 18 (Blocos 4 e 7) · `erros_perfil.csv` · `erros_plano.csv` · `operacao_escala.json` | O modelo identifica `65,6%` das perdas em *Atleta ao Ar Livre*, mas só `30,9%` em *Praticante Indoor Regular* (`152` de `285` falsos negativos). No recorte restrito ao controle da campanha de agosto (`n = 1.371`), mantém `AUC 0,636`, precisão `19,6%` e recall `47,8%` |
| Texto e imagem via IA vs. regras/pixels + ganho real no classificador (Objetivo 5 / Aula 5) | Notebook 18 (Blocos 5 e 7B) · `validacao_extracao_ia.csv` · `experimento_aula5_*.csv` · `experimento_aula5_objetivo5.png` | (1) Piloto multi-fonte (`48` itens): IA empata com pixels em mapas (`91,7%`, 27× mais cara). (2) **Experimento completo em `onboarding` (`src/experimento_extracao_aula5.py`, schema JSON tipado `tema/cita_prova/tem_prazo`):** consistência `100%` (`Kappa = 1,00`) em `n = 200` (2 rodadas); `performance` (`16,8%`), `estetica` (`15,8%`), `cita_prova` (`18,5%`) e `tem_prazo` (`17,0%`) saem ~2× mais que `saude`/`mente` (`7,7%`); ablação temporal Mar+Mai → Jul eleva **AUC `0,650 → 0,668`**, **AP `+0,0200`** (IC 95% `[+0,0086; +0,0329]`, estritamente > 0) e captura **`+13` perdas nos `981` convites** (`+21` no Especialista) por apenas **`R$ 0,48`** deduplicado (`R$ 4,28` sem cache nos `14.753` ativos). Mantido fora do `modelo.joblib` da Onda 1 para evitar viés de seleção em julho e promovido a **candidato #1 da Onda 2** (ADR 037) |
| Atributos extras por regras (não IA) | `ablacao_features_aula5.csv` · `ic_a2_vs_a0.csv` · `ablacao.csv` | `A1` (`pct_ar_livre` com `NaN` nativo + `sem_treino_84d` + `sem_base_uso`) e `A2` (`+8` atributos de regras/estruturados) elevam AP (`+0,007` e `+0,011`, ICs cruzando zero). Mantidos como candidatos da Onda 2; não atribuídos ao Gemini |

## 2. Integração preditivo-generativa (40%)

| O que a rubrica pede | Onde está | O que mostra |
| :--- | :--- | :--- |
| App consome o output do modelo | [app/app.py](../app/app.py) · [app/motor.py](../app/motor.py) | Calcula em tempo real score de ordenação, risco calibrado Platt e ação (`Prevenção`, `Monitoramento`, `Recuperação`) com suporte a corte uniforme e Onda 2 (`Indoor 15%`) |
| Prompt incorpora segmento, score e sinais comportamentais | [app/motor.py](../app/motor.py) (`consultar`) · [app/gemini.py](../app/gemini.py) (`montar_contexto`) | Filtra constantes contratuais na fila de mensais ligados; envia persona, risco, estágio da jornada, variedade, ritmo recente, top 3 sinais comportamentais TreeSHAP, queda de uso, objetivo, tom e tema — sem PII e sem `plano` |
| Personalização por segmento | [app/gemini.py](../app/gemini.py) (`BRIEFING_POR_PERFIL`) | Tom e tema mudam por perfil: direto/energético (*Atleta*), prático/encorajador (*Indoor*) e acolhedor/sem cobrança (*Hábito Fraco*) — alinhado ao Slide 2 |
| Guardrails, retry e degradação graciosa | [app/gemini.py](../app/gemini.py) · [test_gemini_guardrails.py](../tests/test_gemini_guardrails.py) | 6 guardrails regex (ofertas, vazamento de modelo/plano, rótulos internos, suposições sem evidência, vigilância/culpa LGPD e novidades de catálogo) + **1 retry automático** somando tokens de todas as tentativas + fallback local determinístico |
| Qualidade das mensagens e jornada ponta a ponta | `avaliacao_mensagens.csv` · `jornada_d001.json` · Anexo D | **8 de 8 mensagens vigentes** em `exemplos_gemini.json` aprovadas nos guardrails na 1ª tentativa (1 mensagem histórica de 17/12 barrada como evidência da regra de catálogo). Custo médio `R$ 0,00125`/chamada (`R$ 1,22` para 981 tratados vs. reserva de `R$ 2,00`). Colunas `humano_*` prontas para preenchimento pelos dois revisores do grupo |

## 3. Adequação ao problema (20%)

| O que a rubrica pede | Onde está |
| :--- | :--- |
| Interface navegável por usuário não técnico | [app/app.py](../app/app.py) (Streamlit — escolha frente ao Marimo justificada na [ADR 028](../decisoes/028-simulador-local.md)): filas interativas, seletor Onda 1 × Onda 2, **simulador What-If dinâmico**, controle de gasto acumulado de IA contra R\$ 40 mil/mês, registro/download do log de revisões e modo demonstração com 6 perfis sintéticos |
| Código organizado, testado e reproduzível | Separação em `app/` (`app.py`, `motor.py`, `gemini.py`, `api.py`, `revisar.py`), `pyproject.toml` (`pytest` direto com 69 testes passando), API REST opcional + coleção Postman e pacote ZIP autocontido excluindo carteira privada e segredos |
| Operação em escala | [23_melhorias_nota10.md](../notebooks/23_melhorias_nota10.md): pontuar os `14.753` pagantes leva `0,02 s` (`operacao_escala.json`), com plano de monitoramento semanal de calibração/deriva (PSI), custo acumulado de IA e desafiante regularizado em sombra |

## 4. Como executar rapidamente

1. Instalar dependências em Python 3.13: `pip install -r requirements.txt` (ou `requirements-app.txt` no ZIP).
2. Rodar testes automatizados na raiz: `pytest -q` (69 testes no repositório).
3. Abrir o aplicativo: `.\Iniciar Vitaliza.cmd` (ou `.\Iniciar Demonstracao.cmd` para os 6 perfis fictícios na porta `8503`).
4. Conferir análises no [18_semana10.ipynb](../notebooks/18_semana10.ipynb) (Blocos 1 a 7, executável integralmente sobre os agregados públicos).
