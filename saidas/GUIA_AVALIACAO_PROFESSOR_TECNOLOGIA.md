# 💻 Guia de Avaliação — Artefato de Tecnologia (Semana 5)

**Projeto:** Vitaliza — Arquitetura da Retenção Preditiva (Módulo 2 — MBA IA e Dados para Negócios / Inteli)  
**Artefato:** Análise Exploratória de Dados (EDA), Pipeline Medallion, Sustentação Empírica da Segmentação e Mini Deck Analítico  
**Data de Corte Oficial do Case:** `30/09/2026`

---

## 🔗 1. Link do Repositório no GitHub

O código-fonte completo, os notebooks, as tabelas agregadas de auditoria, a suíte de testes automatizados e o registro histórico de decisões (ADRs) estão disponíveis em:

- **Repositório GitHub:**  
  👉 **https://github.com/batalhasgabriele/Vitaliza**

> **Nota sobre Privacidade e Governança (LGPD / Data Room):**  
> Em conformidade com as boas práticas de governança de dados, a camada Bronze (`dados/brutos/` com registros individuais, rotas GPS e textos livres) é estritamente somente leitura e não é exposta publicamente. Todas as tabelas agregadas, métricas auditáveis, gráficos e relatórios gerados pelo pipeline estão versionados em `saidas/semana5_consolidada/` e `saidas/tabelas/`, permitindo a inspeção imediata dos resultados sem necessidade de reprocessamento manual.

---

## ⚡ 2. Roteiro de Avaliação Rápida (Fast-Track para o Professor)

Caso deseje avaliar a entrega técnica de ponta a ponta de forma direta, recomendamos a seguinte ordem de leitura:

1. **História Analítica — Mini Deck de EDA (5 slides):**  
   - 📄 PDF nesta pasta do Drive ou no repositório: [`saidas/semana5_consolidada/mini_deck.pdf`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/mini_deck.pdf)  
   - 🌐 Versão HTML / Markdown: [`saidas/semana5_consolidada/mini_deck.html`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/mini_deck.html) | [`saidas/mini_deck_eda_semana5.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/mini_deck_eda_semana5.md)
2. **Documento Mestre Consolidado (Resolução Completa de Tecnologia + Negócios):**  
   - 📘 [`saidas/resolucao_case_vitaliza_semana5.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/resolucao_case_vitaliza_semana5.md)
3. **Racional Metodológico, Janela Temporal e Reprodutibilidade (ADR 020):**  
   - 🔬 [`notebooks/12_consolidacao_semana5.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/notebooks/12_consolidacao_semana5.md)
4. **Relatório de Qualidade (QA), Testes e Fechamento Independente:**  
   - ✅ [`saidas/qa_entrega_semana5.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/qa_entrega_semana5.md) e [`notebooks/13_fechamento_entrega_semana5.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/notebooks/13_fechamento_entrega_semana5.md)

*(Complemento de Negócios para verificação cruzada nesta pasta do Drive: `Customer_Segmentation_Report_Semana5_Vitaliza`).*

---

## 🎯 3. Mapeamento Oficial: Requisitos do Guia de Artefatos × Arquivos no Repositório

A tabela abaixo conecta cada um dos **5 requisitos obrigatórios** do Artefato de Tecnologia da Semana 5 (conforme o *Guia de Projeto — Entrega de Artefatos — Módulo 2*) aos arquivos exatos onde o trabalho pode ser avaliado:

| # | Requisito do Guia de Artefatos (Tecnologia) | O que foi desenvolvido e validado | Principais Arquivos para Avaliação no GitHub |
| :--- | :--- | :--- | :--- |
| **1** | **Carregar, limpar e visualizar o dataset Vitaliza** | • Arquitetura Medallion (`Bronze → Prata → Ouro`) com preservação imutável dos 14 artefatos brutos (validados por hash SHA-256).<br>• Padronização de fusos horários (conversão de eventos UTC das lojas Apple/Google para `America/Sao_Paulo` UTC-3).<br>• Expurgo de cobranças duplicadas no mesmo ciclo/dia para apuração da receita líquida.<br>• Reconciliação exata do retrato no corte (`30/09/2026`): `64.948` contas cadastradas e `14.753` assinantes pagantes ativos. | • **Pipeline Orquestrador:** [`src/executar_semana5.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/executar_semana5.py)<br>• **Limpeza e Contratos:** [`src/limpeza_qualidade_dados.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/limpeza_qualidade_dados.py) e [`src/auditar_bronze.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/auditar_bronze.py)<br>• **Notebook ETL:** [`notebooks/01_engenharia_dados_medallion.ipynb`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/notebooks/01_engenharia_dados_medallion.ipynb)<br>• **Documentação Técnica:** [`notebooks/00_pipeline_etl_data_quality.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/notebooks/00_pipeline_etl_data_quality.md) e [`docs/registro_limpeza_tratamento_dados.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/docs/registro_limpeza_tratamento_dados.md) |
| **2** | **Identificar padrões e correlações com churn** *(subida em 2026 e marcos de 01/03, 01/06 e 10/08)* | • **Série histórica e subida de 2026:** Evolução do churn de `5,6%/mês` (2025) para `6,6%/mês` (jan–set/2026), com pico em abril/2026 e concentração de risco nos primeiros 90 dias de assinatura.<br>• **Marco 1 (`01/03/2026` — Reajuste Mensal R$ 34,90 → R$ 39,90):** Decomposição por plano e canal.<br>• **Marco 2 (`01/06/2026` — Pesquisa de Saída):** Diagnóstico do ponto cego estrutural (~70% cancelam direto nas lojas Apple/Google sem responder ao formulário web).<br>• **Marco 3 (`10/08/2026` — Campanha A/B de Retenção):** Avaliação *Intention-to-Treat* (ITT) em janela limpa de 30 dias, demonstrando ausência de efeito médio global e risco de *backfire* (*Sleeping Dogs*) em clientes antigos de baixa atividade. | • **Scripts de EDA e Marcos:** [`src/consolidar_semana5.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/consolidar_semana5.py), [`src/processar_eda.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/processar_eda.py) e [`src/analisar_eda_marcos.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/analisar_eda_marcos.py)<br>• **Notebook EDA:** [`notebooks/02_eda_e_hipoteses.ipynb`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/notebooks/02_eda_e_hipoteses.ipynb)<br>• **Relatórios Analíticos:** [`saidas/eda_e_hipoteses_vitaliza.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/eda_e_hipoteses_vitaliza.md) e [`saidas/eda_etapa3_marcos_2026.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/eda_etapa3_marcos_2026.md)<br>• **Tabelas Auditáveis:** [`saidas/semana5_consolidada/tabelas/coorte_90d.csv`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/tabelas/coorte_90d.csv) e [`saidas/semana5_consolidada/tabelas/campanha.csv`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/tabelas/campanha.csv) |
| **3** | **Gerar os gráficos que entram no relatório e no deck** | • Geração programática e reprodutível de todas as visualizações a partir das mesmas tabelas agregadas da camada Ouro.<br>• Verificação automatizada de integridade visual e de renderização HTML/PDF (`qa_visual.json` e `qa_pdf.json`). | • **Geradores Visuais:** [`src/consolidar_semana5.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/consolidar_semana5.py) e [`src/gerar_graficos_eda.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/gerar_graficos_eda.py)<br>• **Gráficos Consolidados:** [`saidas/semana5_consolidada/personas.png`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/personas.png), [`coorte_60d.png`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/coorte_60d.png), [`saida_90d.png`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/saida_90d.png), [`campanha.png`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/campanha.png), [`prioridades.png`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/prioridades.png)<br>• **Gráficos Históricos EDA:** [`saidas/churn_mensal_2025_2026.png`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/churn_mensal_2025_2026.png), [`saidas/marcos_2026.png`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/marcos_2026.png), [`saidas/ponto_cego_cancelamentos.png`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/ponto_cego_cancelamentos.png) |
| **4** | **Sustentar empiricamente a segmentação** *(sem vazamento de target)* | • Clusterização K-Means sobre os `14.753` pagantes ativos usando **5 variáveis comportamentais** em janela comum de **84 dias** anteriores ao corte (**sem usar informação de quem saiu**).<br>• Tratamento explícito de recém-entrados (`< 30 dias` de casa, $n=1.119$) com flag de classificação provisória para não distorcer os centroides.<br>• Comparação empírica entre $k=3$ e $k=4$, estabilidade via *bootstrap* e validação histórica de saída em coortes de 60 dias anteriores ao desfecho:<br>  1. **Atleta ao Ar Livre** ($n=6.797$ · $46,1\%$)<br>  2. **Praticante Indoor Regular** ($n=5.109$ · $34,6\%$)<br>  3. **Hábito Fraco** ($n=2.847$ · $19,3\%$) | • **Código de Segmentação:** [`src/consolidar_semana5.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/consolidar_semana5.py) e [`src/metricas_semana5.py`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/src/metricas_semana5.py)<br>• **Notebook de Clusterização:** [`notebooks/03_segmentacao_clusters.ipynb`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/notebooks/03_segmentacao_clusters.ipynb)<br>• **Documentação Metodológica:** [`notebooks/12_consolidacao_semana5.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/notebooks/12_consolidacao_semana5.md)<br>• **Tabelas Empíricas:** [`saidas/semana5_consolidada/tabelas/selecao_k.csv`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/tabelas/selecao_k.csv), [`perfil_personas.csv`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/tabelas/perfil_personas.csv), [`coortes_60d.csv`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/tabelas/coortes_60d.csv) e [`prioridades.csv`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/tabelas/prioridades.csv) |
| **5** | **Contar a história analítica em um Mini Deck** | • Apresentação objetiva em **5 slides** (formato *"1 Tabela + 1 Gráfico + Mensagens Centrais"*), conectando qualidade e corte temporal, formação de hábito nos 90 dias, segmentação comportamental sem vazamento, avaliação histórica de saída e aprendizado experimental da campanha de agosto. | • **Mini Deck (PDF):** [`saidas/semana5_consolidada/mini_deck.pdf`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/mini_deck.pdf)<br>• **Mini Deck (HTML):** [`saidas/semana5_consolidada/mini_deck.html`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/mini_deck.html)<br>• **Fonte Markdown:** [`saidas/mini_deck_eda_semana5.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/mini_deck_eda_semana5.md) |

*(Para consultar a matriz completa cruzando os requisitos de Negócios e Tecnologia, veja também [`docs/matriz_requisitos_semana5.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/docs/matriz_requisitos_semana5.md)).*

---

## 🛡️ 4. Governança de Engenharia, Testes Automatizados e ADRs

Além dos artefatos exigidos no guia, o repositório implementa práticas de engenharia de software e reprodutibilidade científica:

- **28 Testes Automatizados Aprovados (`pytest`):**  
  Localizados na pasta [`tests/`](https://github.com/batalhasgabriele/Vitaliza/tree/HEAD/tests) (`test_data_cleaning.py`, `test_eda_metrics.py`, `test_segmentation_validation.py`, `test_consolidacao_semana5.py`, `test_pacote_semana5.py`). O resultado da execução consta em [`saidas/semana5_consolidada/tabelas/qa_fechamento.json`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/saidas/semana5_consolidada/tabelas/qa_fechamento.json).
- **Registro Histórico de Decisões (ADRs 001 a 024):**  
  Índice completo em [`decisoes.md`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/decisoes.md) e arquivos individuais na pasta [`decisoes/`](https://github.com/batalhasgabriele/Vitaliza/tree/HEAD/decisoes).

---

## ⚙️ 5. Como Reproduzir o Pipeline Localmente (Opcional)

1. **Exploração imediata (sem necessidade dos dados brutos):**  
   Os notebooks [`02_eda_e_hipoteses.ipynb`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/notebooks/02_eda_e_hipoteses.ipynb) e [`03_segmentacao_clusters.ipynb`](https://github.com/batalhasgabriele/Vitaliza/blob/HEAD/notebooks/03_segmentacao_clusters.ipynb) podem ser abertos e executados diretamente a partir dos agregados versionados no repositório:
   ```bash
   pip install -r requirements-notebooks.txt
   pytest -q
   ```

2. **Reprodução completa desde a camada Bronze (com os 14 arquivos do Data Room em `dados/brutos/`):**
   ```bash
   python src/executar_semana5.py
   python src/revisar_notebooks_semana5.py
   ```

