# ADR 037: Experimento completo do Objetivo 5 / Aula 5 (extração JSON tipada via Gemini no XGBoost)

- **Data:** 20/12/2026
- **Autor(a) / Responsável:** Gabriele Batalha / Equipe de Tecnologia (aguarda aprovação final do grupo no PR `dev -> main`)
- **Branch / Worktree:** `dev`
- **Status:** Implementada localmente · aguarda aprovação final no PR `dev -> main`

---

## 1. Contexto e Motivação
Até a ADR 036, a avaliação de extração de texto/imagem via IA generativa cobria apenas 48 itens (12 por fonte, prompt binário sem schema tipado) e **não havia testado empiricamente o ganho preditivo de atributos extraídos pelo Gemini dentro do classificador**, deixando em aberto o Objetivo 5 do enunciado do case v1 e o rito completo da Aula 5 (amostra de 200 itens em 2 rodadas + schema JSON tipado + ablação temporal + custo-benefício).

## 2. Decisão Adotada e Resultados Empíricos (`src/experimento_extracao_aula5.py`)
Executamos o protocolo completo da Aula 5 sobre `onboarding_limpo.parquet` (0 alertas de PII; nenhum identificador enviado à API; cache individual mantido apenas localmente em `dados/processados/ouro/`, fora do Git):

1. **Consistência em 2 rodadas (`n = 200` respostas úteis, `random_state = 0`, `responseSchema` JSON tipado `tema / cita_prova / tem_prazo`):**
   - Concordância exata Rodada 1 × Rodada 2 = **`100,0%` (`Kappa = 1,000`)** nos três campos (`tema`, `cita_prova`, `tem_prazo`), com concordância de `99,0%` (`cita_prova`) e `99,5%` (`tem_prazo`) contra regras regex Nível 1.
   - Custo unitário real (Gemini 3.1 Flash-Lite em lotes): **`R$ 0,000290/item`** (`R$ 4,28` para `14.753` ativos sem cache; **`R$ 0,48`** para `100%` dos `1.635` textos úteis distintos do público acionável em março, maio e julho, cobrindo `5.724` registros).
2. **Sinal comportamental nos `5.509` mensais com renovação ligada em julho (Passo 5 da Aula 5):**
   - A saída em 60 dias mais que dobra conforme o tema extraído pelo Gemini: **`performance` (`16,8%`)** e **`estetica` (`15,8%`)** contra **`saude` (`7,8%`)** e **`mente` (`7,7%`)**.
   - Assinantes com **`cita_prova = Sim` (`18,5%` vs. `10,6%`)** ou **`tem_prazo = Sim` (`17,0%` vs. `10,2%`)** confirmam empiricamente em escala o mecanismo de meta com data de validade (Caso Júlia Almeida, Aula 1).
3. **Ablação preditiva real no XGBoost (Mar+Mai → Jul, `5.509` mensais ligados; 1.000 bootstraps pareados):**
   - **Global Baseline (12 vars · app):** `AUC = 0,6498` · `AP = 0,1976` · `Top-300 = 76` · `Top-981 = 208`.
   - **+ Regras regex Nível 1 (`R$ 0,00`):** `AUC = 0,6582` · `AP = 0,2118` (`ΔAP = +0,0142`, IC 95% `[+0,0020; +0,0261]`) · `Top-300 = 89` · `Top-981 = 211` (`+3`).
   - **+ Gemini JSON Schema Nível 2 (`R$ 0,48` deduplicado):** **`AUC = 0,6675`** · **`AP = 0,2176`** (**`ΔAP = +0,0200`**, IC 95% **`[+0,0086; +0,0329]`**) · **`Top-300 = 93`** (`+17`) · **`Top-981 = 221`** (**`+13` perdas adicionais capturadas**).
   - No modelo **Especialista (100% coberto em treino e teste)**: `AUC` sobe de `0,6485` para **`0,6688`** (`ΔAP = +0,0169`, IC 95% `[+0,0045; +0,0292]`; `Top-981` de `197` para `218`, **`+21` perdas**).
4. **Decisão operacional:**
   - **Custo-benefício comprovado:** com ganho proporcional ao risco (`+13` perdas na fila de `981` ≈ `+1,48` retidos × `R$ 94,72` ≈ **`+R$ 140/onda`**), a extração tipada do onboarding se paga com sobra (>30× sobre `R$ 4,28` sem cache e >290× sobre `R$ 0,48` com cache).
   - **Preservação do modelo congelado na Onda 1:** como julho já participou da seleção do corte e do modelo da Onda 1, mantemos `modelo.joblib` congelado (12 atributos, números do deck preservados) e **promovemos `XGBoost + Gemini JSON Schema (tema, cita_prova, tem_prazo)` (combinado à regularização `d=3, L2=5` e calibração Platt) como candidato prioritário para a Onda 2** após validação prospectiva no gabarito de 29/11.

## 3. Consequências e Impacto
- Fecha empiricamente o Objetivo 5 do case v1 e todos os passos da Aula 5, com evidência pública em `experimento_aula5_*.csv/json`, gráfico `experimento_aula5_objetivo5.png` e **Bloco 7B** do `notebooks/18_semana10.ipynb`.
- Custo total real de API do experimento completo (2 rodadas de 200 + cache deduplicado de 1.635 strings): **`R$ 0,60`**.
