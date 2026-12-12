# Plano de Melhorias — Feedback de Tecnologia (Semana 5)

**Fonte do feedback:** [`instrucoes-case/Feedback_Semana5_Tech.md`](../instrucoes-case/Feedback_Semana5_Tech.md) (Nota parcial: **6,50 / 10,00**)  
**Branch de trabalho:** `dev` (merge para `main` apenas via PR revisado por outro integrante após aprovação do grupo)  
**Última atualização:** 12/12/2026  

---

## Legenda de Status

- **Feito** — Concluído, validado e propagado nos arquivos impactados.
- **Fazendo** — Etapa em andamento (parte dos itens concluída, restante pendente).
- **A fazer** — Ainda não iniciado ou aguardando decisão do grupo.

---

## Painel Resumo das Etapas e Dependências

| Etapa | Foco Principal | Critérios | Depende de | Pode rodar em paralelo com | Status |
|:---:|:---|:---:|:---|:---|:---:|
| **Etapa 0** | Formalização deste plano e rastreabilidade em `docs/` | 1.1, 2.3 | Nenhuma | — | **Feito** |
| **Etapa 1** | Saneamento do repositório, privacidade (PII), requisitos e governança Git | 1.1, 2.3 | Nenhuma | Etapas 2 e 6A (higiene documental) | **Feito** |
| **Etapa 2** | Pendências de limpeza e engenharia de dados | 3.1 | Nenhuma *(recomendado alinhar `requirements.txt` da Etapa 1 para rodar `pytest`)* | Etapas 1 e 6A (higiene documental) | **Feito** |
| **Etapa 3** | EDA da carteira de assinantes e das variáveis do K-Means | 3.2 | **Etapa 2** *(para consolidar números sobre a Prata atualizada)* | Etapa 1 e 6A *(esboço já pode iniciar)* | **Feito** |
| **Etapa 4** | Refinamento técnico da segmentação, robustez e caracterização completa | 3.3, 3.4 | **Etapa 3** + decisão do grupo sobre população | Etapa 5B *(comparação justa de planos)* e 6A | **Feito** |
| **Etapa 5** | Interpretação de risco, inversão maio × julho e comparação justa de planos | 3.5 | **Etapa 4** *(para coortes maio × julho por segmento)*; **Nenhuma** *(para comparação mensal × anual com mesma exposição)* | Etapa 4 *(frente de planos)* e 6A | **Feito** |
| **Etapa 6** | Consolidação documental, narrativa executiva, PDFs e QA final | 1.2, 1.3, 2.1, 2.2 | **6A (higiene de ADRs/índice/typos):** Nenhuma<br>**6B (narrativa, executivo, PDFs e QA):** **Etapas 1, 3, 4 e 5** | **6A** concluída; **6B** aguarda Etapas 1, 3, 4 e 5 | **Fazendo** |

### Mapa de Dependências e Sugestão de Paralelismo (5 Integrantes)

```mermaid
flowchart TD
    E1["Etapa 1\nAmbiente, Requisitos e Git\n(Independente)"]
    E2["Etapa 2\nLimpeza e Divergências (3.1)\n(Independente)"]
    E6A["Etapa 6A\nHigiene Documental: ADR 005,\nÍndice decisoes.md, Typos\n(Independente)"]
    E5B["Etapa 5B\nComparação Justa Mensal × Anual\n(Independente)"]

    E2 --> E3["Etapa 3\nEDA Carteira e Variáveis K-Means (3.2)"]
    E3 --> E4["Etapa 4\nRefinamento K-Means, Robustez\ne Caracterização (3.3 e 3.4)"]
    E4 --> E5A["Etapa 5A\nCoortes Maio × Julho\npor Segmento (3.5)"]

    E1 --> E6B["Etapa 6B\nDocumento Principal, Executivo,\nMini Deck, PDFs e QA Final"]
    E3 --> E6B
    E4 --> E6B
    E5A --> E6B
    E5B --> E6B
    E6A --> E6B
```

> **Como dividir entre o grupo agora sem bloqueio:** até **4 frentes podem rodar simultaneamente desde já** — (1) **Etapa 1** (ambiente/requisitos/organização de `saidas/`), (2) **Etapa 2** (e-mails duplicados + divergências abril/renovação + registro `uso_mensal`), (3) **Etapa 5B** (comparação justa mensal × anual com mesma exposição) e (4) **Etapa 6A** (ADR 005, índice `decisoes.md`, remoção de narrações de sessão e erro `1.27`). Assim que a Etapa 2 fechar, libera o caminho crítico **Etapa 3 → Etapa 4 → Etapa 5A → Etapa 6B**.

---

## Decisões Pendentes de Alinhamento com o Grupo

Para corrigir os apontamentos dos critérios **1.1** e **2.3** (evitar decisões unilaterais sem registro de discussão do time):

1. **Histórico antigo do Git (`git filter-repo`) — DECIDIDO ([ADR 026](../decisoes/026-preservacao-historico-git-sem-filter-repo.md)):** já removemos `dados/processados/` do rastreamento atual e o grupo decidiu **não apagar/reescrever o histórico antigo do Git** (`git filter-repo`), preservando a rastreabilidade e a estabilidade das branches da equipe.
2. **População da segmentação — DECIDIDO ([ADR 027](../decisoes/027-populacao-segmentacao-84d-refinamento-etapa4.md)):** mantida a população de pagantes ativos na janela de 84 dias (Opção A, ADR 020) com as correções técnicas de redundância de frequência, imputação neutra para os `916` inativos, bateria completa de robustez (`n = 50` + escalonadores) e retrato externo completo das personas.

---

## Detalhamento por Etapa

### Etapa 0 — Formalização do Plano na Pasta `docs/` — **Feito**
- [x] **Feito:** Consolidar os 11 critérios do feedback em etapas sequenciais e salvar em [`docs/plano_melhorias_semana5_tech.md`](plano_melhorias_semana5_tech.md).

---

### Etapa 1 — Saneamento do Repositório, Privacidade (PII) e Ambiente — **Feito**
*Critérios atendidos: **1.1 Ambiente e contribuição** e **2.3 Conexão com o módulo (uso de IA)**.*  
**Dependência:** **Nenhuma** (pode ser executada imediatamente em paralelo às Etapas 2, 5B e 6A). **Desbloqueia:** `pytest`/ambiente padronizado para validação da Etapa 2 em diante e fechamento da Etapa 6B.

- [x] **Feito:** Remover `dados/processados/` do rastreamento atual do Git (`git rm -r --cached dados/processados/`, 23 arquivos / 147,12 MB preservados apenas localmente), adicionar `dados/processados/` ao [`.gitignore`](../.gitignore) e atualizar a [ADR 002](../decisoes/002-governanca-seguranca-repositorio.md) em conformidade com `GOV-004` e [`README.md`](../README.md).
- [x] **Feito (Decisão em grupo — [ADR 026](../decisoes/026-preservacao-historico-git-sem-filter-repo.md)):** Definido que **não** haverá limpeza/reescrita do histórico antigo do Git (`git filter-repo`), preservando a trilha de commits e evitando `force-push` destrutivo na equipe.
- [x] **Feito:** Eliminadas as 6 cópias locais duplicadas soltas na raiz de `dados/processados/` (~82,8 MB), mantendo apenas a estrutura oficial `prata/` e `ouro/` gerada pelo pipeline.
- [x] **Feito:** Unificar `requirements.txt`, `requirements-data.txt` e `requirements-notebooks.txt` em um único [`requirements.txt`](../requirements.txt) limpo e testado no `.venv` (14 dependências diretas, incluindo `pytest` e `tabulate`), atualizando as referências em `README.md`, `src/` e `notebooks/`.
- [x] **Feito:** Movidos os 7 artefatos superados da raiz de `saidas/` (`curva_sobrevivencia_lifetime.png`, `auc_roc_ranking.png`, `segmentacao_etapa4.md` e 4 PNGs `segmentacao_*.png`) para `saidas/historico_antes_adr020/` e atualizadas as referências em `src/`.

---

### Etapa 2 — Pendências de Limpeza e Engenharia de Dados — **Feito**
*Critério atendido: **3.1 Aplicação das técnicas de limpeza e preparação dos dados**.*  
**Dependência:** **Nenhuma** (pode rodar em paralelo às Etapas 1, 5B e 6A; recomenda-se unificar `requirements.txt` na Etapa 1 para rodar `pytest`). **Desbloqueia:** Etapa 3 (EDA sobre a Prata atualizada).

- [x] **Feito:** Implementada regra `USR-008` (`identificar_emails_duplicados()`) em [`src/limpeza_qualidade_dados.py`](../src/limpeza_qualidade_dados.py) para os **959 pares (1.918 contas)** com e-mail duplicado case-insensitive, criando `email_normalizado`, `flag_email_duplicado` e `id_pessoa_canonico` (`0` pares com ambas contas ativas em 30/09/2026 — impacto nulo nos `14.753` ativos e na segmentação).
- [x] **Feito:** Fechada em [`src/auditar_divergencias_semana5.py`](../src/auditar_divergencias_semana5.py) a investigação de **abril** (`1.160` UTC − `3` + `1` = `1.158`, diferença de `4` casos / `0,03 p.p.` vs. `1.154`, ambos `8,1%`) e das **5 divergências de renovação** (`0,03%` dos ativos; todas com `renovacao` bem-sucedida após o último desligamento, 4 com toggles invertidos no mesmo dia).
- [x] **Feito:** Registradas no [`docs/registro_limpeza_tratamento_dados.md`](registro_limpeza_tratamento_dados.md) a regra `USR-008`, o fechamento quantitativo de `REC-021` e a armadilha `USO-005` da tabela `uso_mensal` (omissão de treinos de relógios Garmin/Apple Health).
- [x] **Feito:** Adicionado teste unitário para `USR-008` em [`tests/test_limpeza_qualidade_dados.py`](../tests/test_limpeza_qualidade_dados.py).

---

### Etapa 3 — EDA da Carteira de Assinantes e das Variáveis do K-Means — **Feito**
*Critério atendido: **3.2 Análise exploratória de dados**.*  
**Dependência:** **Etapa 2** (para fechar os números finais sobre a camada Prata tratada com `USR-008` e divergências resolvidas). **Desbloqueia:** Etapa 4 (justificativa empírica das variáveis e transformações do K-Means) e Etapa 6B.

- [x] **Feito:** Criado em [`src/eda_carteira_kmeans.py`](../src/eda_carteira_kmeans.py) o retrato descritivo completo da carteira ativa (`14.753` assinantes: plano, canal de cobrança, aquisição, idade, região, relógio e tempo de casa) em `retrato_carteira_ativos.csv` e `retrato_carteira_ativos.png`.
- [x] **Feito:** Exploradas as **5 variáveis candidatas do K-Means** na mesma população e janela de 84 dias (`eda_variaveis_kmeans_84d.csv`, `correlacao_variaveis_kmeans_84d.csv` e `eda_variaveis_kmeans_84d.png`), separando os `916` inativos dos `827` praticantes 100% indoor e evidenciando Spearman `ρ = 0,884` entre `treinos_mes` e `regularidade`.
- [x] **Feito:** Gerado o **gráfico Antes × Depois de `p99` e `log1p`** (`saidas/semana5_consolidada/transformacao_log1p_p99.png`) justificando visualmente a compressão da cauda longa (`91,3 → 3,43`).
- [x] **Feito:** Atualizado [`notebooks/02_eda_e_hipoteses.ipynb`](../notebooks/02_eda_e_hipoteses.ipynb) via [`src/atualizar_documentacao_semana5.py`](../src/atualizar_documentacao_semana5.py) na ordem narrativa: carteira → variáveis da segmentação → transformações → padrões de churn e marcos de 2026, com testes em [`tests/test_eda_carteira_kmeans.py`](../tests/test_eda_carteira_kmeans.py).

---

### Etapa 4 — Refinamento Técnico da Segmentação e Caracterização Completa — **Feito**
*Critérios atendidos: **3.3 Aplicação das técnicas de segmentação** e **3.4 Caracterização dos segmentos e contexto de negócio**.*  
**Dependência:** **Etapa 3** (exploração das variáveis e transformações) + **decisão em grupo sobre população** (84 dias ativos vs. base inteira). **Desbloqueia:** Etapa 5A (coortes maio × julho por segmento) e Etapa 6B (personas, documento principal e executivo).

- [x] **Feito:** Substituir o nome **"Treino em Casa Guiado"** por **"Praticante Indoor Regular"** em [`src/consolidar_semana5.py`](../src/consolidar_semana5.py), [`src/personas_k3_deck.py`](../src/personas_k3_deck.py), saídas consolidadas (CSVs, PNGs, HTMLs e relatórios Markdown vigentes), templates e guias, com registro formal na [ADR 025](../decisoes/025-renomeacao-segmento-praticante-indoor-regular.md) e em [`decisoes.md`](../decisoes.md).
- [x] **Feito (Decisão em grupo — [ADR 027](../decisoes/027-populacao-segmentacao-84d-refinamento-etapa4.md)):** Mantida a população de pagantes ativos na janela de 84 dias (Opção A) com as correções técnicas da Etapa 4.
- [x] **Feito:** Revista a redundância entre `treinos_mes` e `regularidade` (`ρ = 0,884`) e avaliado o ganho marginal de `dias_semana_pretendidos`, `n_modalidades` e unificação `hiit`+`funcional` (`diagnostico_variaveis_kmeans.csv`), adotando o modelo parcimonioso de 2 variáveis ortogonais (`sil = 0,617`, `DB = 0,596`).
- [x] **Feito:** Corrigida a atribuição de `pct_ar_livre = 0%` para os `916` inativos na janela (`n_treinos == 0`) via imputação neutra pela média dos praticantes (`0,542`), mantendo 100% dos inativos em **Hábito Fraco** sem viés indoor.
- [x] **Feito:** Explicado o que `k = 2` e `k = 5` separam (`comparacao_k2_k3_k5.csv`) e incluído o gráfico combinado de **cotovelo + silhueta + Davies-Bouldin** (`saidas/semana5_consolidada/selecao_k.png`).
- [x] **Feito:** Executado o **teste de robustez completo** (`robustez_segmentacao.csv`): `RobustScaler` (`ARI = 0,962`), `MinMaxScaler` (`ARI = 0,948`), sem `log1p` (`ARI = 0,507`), `10` sementes (`ARI = 1,000`) e **bootstrap com `n = 50` reamostragens** (`ARI médio = 0,9986`, mínimo `0,9916`).
- [x] **Feito:** Enriquecida a caracterização de cada segmento com **variáveis externas ao modelo** (`caracterizacao_externa_segmentos.csv`, `poder_discriminacao_variaveis_externas.csv` e `perfil_externo_segmentos.png`), evidenciando **o que diferencia** vs. **o que não diferencia** os grupos — incluindo separação explícita de **Plano Anual vs. Mensal** no painel de tempo de casa (eliminando o efeito de composição/Paradoxo de Simpson), paleta harmonizada e nota explicativa de rodapé.
- [x] **Feito:** Conectado cada segmento a decisões de **produto, conteúdo e comunicação**, além de retenção, e atualizado [`notebooks/03_segmentacao_clusters.ipynb`](../notebooks/03_segmentacao_clusters.ipynb).

---

### Etapa 5 — Interpretação de Risco, Coortes (Maio × Julho) e Comparação Justa de Planos — **Feito**
*Critério atendido: **3.5 Interpretação dos resultados e insights**.*  
**Dependência:** Divide-se em duas frentes — **5A (coortes maio × julho por segmento)** depende da **Etapa 4**; **5B (comparação mensal × anual com mesma exposição)** tem **nenhuma dependência** e pode rodar em paralelo desde já. **Desbloqueia:** Etapa 6B.

- [x] **Feito:** Trazida a **inversão da ordem de risco entre as coortes de maio e julho** (sob ADR 027) para o texto principal e gráfico comparativo (`coorte_60d.png`): em maio, Atleta `19,6%` (`64,8%` do volume) > Hábito Fraco `14,4%`; em julho, Hábito Fraco `24,8%` > Atleta `12,4%` (mas Atleta ainda concentra `51,1%` do volume), fundamentando a estratégia em duas frentes.
- [x] **Feito:** Refeita a comparação entre plano mensal e anual sob **mesma exposição contratual** em [`src/metricas_semana5.py`](../src/metricas_semana5.py) (`comparar_planos_mesma_exposicao()`), gerando `comparacao_planos_justa.csv` e `comparacao_planos_justa.png` (375d: `57,0%` vs. `35,6%`; por vencimento/ciclo em 2026: `45,1%` anual vs. `10,9%` mensal; decisão de saída opt-out+exp. em 90d: `23,4%` vs. `12,4%`), complementando o tempo de casa por plano em `perfil_externo_segmentos.png` e retirando a manchete enviesada de 90 dias.
- [x] **Feito:** Substituído o excesso de conferências defensivas em [`src/consolidar_semana5.py`](../src/consolidar_semana5.py) por leitura estratégica direta e adicionado teste unitário em [`tests/test_consolidacao_semana5.py`](../tests/test_consolidacao_semana5.py).

---

### Etapa 6 — Consolidação Documental, Narrativa Executiva e QA Final — **Fazendo**
*Critérios atendidos: **1.2 Documento executivo**, **1.3 Documentação técnica**, **2.1 Conteúdo** e **2.2 Storytelling**.*  
**Dependência:** Divide-se em duas frentes — **6A (higiene documental: ADR 005, índice `decisoes.md`, narrações de sessão e erro `1.27`)** tem **nenhuma dependência** e pode começar imediatamente; **6B (documento principal único, executivo/mini deck sem jargão, PDFs finais e QA)** depende das **Etapas 1, 3, 4, 5 e 6A**.

- [x] **Feito:** Corrigir a [ADR 005](../decisoes/005-diretrizes-modelagem-e-hipoteses.md) contra a base real da Vitaliza (removida menção a "telefone", alinhado `idade` ao `AUC = 0,5088` da [ADR 006](../decisoes/006-eda-e-portfolio-hipoteses-mece.md), mantendo `idade` para análise descritiva/exploratória sob salvaguarda ética da LGPD).
- [x] **Feito:** Refazer [`decisoes.md`](../decisoes.md) em uma **única tabela ordenada** (001 a 025), removendo a tabela duplicada no meio das instruções.
- [x] **Feito:** Apagar narrações de sessão de agente sobre Drive/AdaLove em [`docs/plano_entrega_semana5.md`](plano_entrega_semana5.md), [`saidas/qa_entrega_semana5.md`](../saidas/qa_entrega_semana5.md), [`docs/resolucao_mestre_semana5.template.md`](resolucao_mestre_semana5.template.md) e [`saidas/resolucao_case_vitaliza_semana5.md`](../saidas/resolucao_case_vitaliza_semana5.md), e corrigir `1.27` → `1.270` em [`saidas/customer_segmentation_report_semana5.md`](../saidas/customer_segmentation_report_semana5.md) (corrigindo também a causa raiz em [`src/consolidar_semana5.py`](../src/consolidar_semana5.py) com `disable_numparse=True`).
- [ ] **A fazer:** Eleger **1 documento principal** reestruturado na linha narrativa única (**Assinantes → EDA das variáveis → Segmentação → Perfis/Personas → Churn e coortes → Ações e limites**) e fazer os demais artefatos apontarem para ele.
- [ ] **Em andamento:** Reescrever os documentos executivos (`relatorio_executivo`, `mini_deck` e [`src/gerar_deck_semana5_pptx.py`](../src/gerar_deck_semana5_pptx.py)) abrindo pelos segmentos em linguagem de negócio, traduzindo todo o jargão (`ITT`, `p ajustado`, `silhueta`, `ARI`, `log1p`, `z-score`, `Bronze`, `saída composta`), removendo o slide de processo/qualidade de dados, eliminando parágrafos repetidos entre personas e reunindo as ressalvas em 1 bloco de Limitações. *(Parcialmente iniciado: `perfil_externo_segmentos.png` já redesenhado com acabamento executivo, paleta harmonizada e nota objetiva, incorporado em `mini_deck.html` e `relatorio_executivo.html`; pendente a reescrita textual completa e tradução do jargão.)*
- [ ] **A fazer:** Reexportar `saidas/semana5_consolidada/relatorio_executivo.pdf` e `saidas/semana5_consolidada/mini_deck.pdf` a partir dos HTMLs finais e executar `pytest` + revisão cruzada por outro integrante antes do PR final para `main`.

---

## Rastreabilidade Completa (Feedback → Plano)

| Critério | Conceito Atual | Ação no Plano | Etapa | Status |
|:---|:---:|:---|:---:|:---:|
| **1.1** Ambiente e contribuição | Atende parcialmente | Remover `dados/processados/` do Git + ADR 002 | 1 | **Feito** |
| **1.1** Ambiente e contribuição | Atende parcialmente | Unificar `requirements*.txt`, limpar cópias soltas e mover artefatos superados para histórico | 1 | **Feito** |
| **1.2** Documento executivo | Atende parcialmente | Abrir pelos segmentos, traduzir jargão, personas distintas, bloco único de limites, corrigir 90d | 6 | **Fazendo** |
| **1.3** Documentação técnica | Atende parcialmente | Corrigir ADR 005, refazer índice `decisoes.md`, apagar narração de sessão, corrigir `1.27` | 6A | **Feito** |
| **1.3** Documentação técnica | Atende parcialmente | Revisão por pares antes do merge na `main` | 6B | **A fazer** |
| **2.1** Conteúdo | Atende parcialmente | Inverter foco para assinantes e segmentos, com churn como leitura deles | 6 | **A fazer** |
| **2.2** Storytelling | Atende parcialmente | Fluxo único da base às variáveis, segmentos e ações; 1 documento principal | 6 | **A fazer** |
| **2.3** Conexão com o módulo | Atende | Registrar plano, aprovação do grupo e conferência humana nos trabalhos com IA | 0, 1 | **Feito** |
| **3.1** Limpeza e preparação | Atende | 959 e-mails duplicados (`USR-008`), divergências abril/renovação (`REC-021`), armadilha `uso_mensal` (`USO-005`) | 2 | **Feito** |
| **3.2** EDA | Atende parcialmente | Retrato da carteira, distribuição das 5 variáveis (84d), gráfico `log1p`/p99 e notebook 02 reordenado | 3 | **Feito** |
| **3.3** Técnicas de segmentação | Atende | Redundância frequência, `pct_ar_livre` de inativos, `k=2`/`k=5` + gráfico, robustez (`n>=50`) + ADR 027 | 4 | **Feito** |
| **3.4** Caracterização dos segmentos | Atende parcialmente | Trocar nome para **Praticante Indoor Regular** + ADR 025 | 4 | **Feito** |
| **3.4** Caracterização dos segmentos | Atende parcialmente | Variáveis externas, o que diferencia vs. não diferencia, ações de produto/conteúdo/comunicação | 4 | **Feito** |
| **3.5** Interpretação e insights | Atende parcialmente | Inversão maio × julho no texto/gráfico e comparação justa mensal × anual em 3 lentes (`comparacao_planos_justa.png`) | 5 | **Feito** |
