# Vitaliza · Retenção preditiva

## Semana 10 · Case v1

[Plano de entrega e revisão do grupo](docs/plano_entrega_semana10.md) · [Notebook de decisão](notebooks/18_semana10.ipynb) · [Aplicativo e API](notebooks/17_app_local.md) · [Como reproduzir](notebooks/21_fechamento_semana10_v1.md) · [ADR 033](decisoes/033-fechamento-semana10-v1.md)

Na máquina de preparação, abra `saidas/semana10/ENTREGA/01_Conselho.html`. No slide 5, compare o saldo com um, dois e três meses de retenção adicional. A pasta reúne o PDF, a planilha editável, os anexos e o ZIP com demonstração, sem a carteira de origem. O pacote não é publicado pelos scripts.

Para executar no seu computador sem a base, extraia o ZIP e siga `00_LEIA-ME.md`. Para rever as contas no repositório, execute o notebook 18 com os agregados. Não use as projeções dos rascunhos anteriores para esta entrega.

## Semana 5 · Histórico (ADR 020 + ADR 025 + ADR 027)
- **Documento principal único (comece por aqui):** [Resolução mestre — leitura consolidada do case](saidas/resolucao_case_vitaliza_semana5.md) *(Assinantes → EDA 84d → Segmentação → Personas → Risco Maio × Julho & Planos → Ações e Limitações)*.
- **Artefatos executivos (linguagem de negócio):**
  - [Relatório executivo PDF — 6 páginas](saidas/semana5_consolidada/relatorio_executivo.pdf) · [HTML](saidas/semana5_consolidada/relatorio_executivo.html) · [Markdown](saidas/customer_segmentation_report_semana5.md)
  - [Mini deck PDF — 5 slides](saidas/semana5_consolidada/mini_deck.pdf) · [HTML](saidas/semana5_consolidada/mini_deck.html) · [Markdown](saidas/mini_deck_eda_semana5.md)
- **Notebooks, QA e governança:** [02_eda_e_hipoteses.ipynb](notebooks/02_eda_e_hipoteses.ipynb) · [03_segmentacao_clusters.ipynb](notebooks/03_segmentacao_clusters.ipynb) · [Matriz dos requisitos](docs/matriz_requisitos_semana5.md) · [QA e impacto](saidas/qa_entrega_semana5.md) · [Decisões (ADRs 001–027)](decisoes.md).
- Pacote final: `saidas/entrega_semana5/` e `saidas/entrega_semana5.zip` (gerados localmente, fora do Git).

PDF permite pré-visualização no Drive; HTML é autossuficiente: baixar e abrir no navegador. Para entregar, colocar relatório, mini deck, código/decisões e índice em uma pasta pública do Drive. Cada aluno submete seu link na Adalove. Publicação não é feita pelos scripts.

## Executar
Python com `requirements.txt` (arquivo único de dependências do projeto). Executar da raiz:
```powershell
uv run --with-requirements requirements.txt python src/executar_semana5.py
uv run --with-requirements requirements.txt python src/revisar_notebooks_semana5.py
```
Se apenas Prata estiver disponível: `python src/consolidar_semana5.py` gera a consolidação. Não confundir com execução completa desde Bronze.

Para validar a portabilidade: `uv run --with-requirements requirements.txt python src/validar_portabilidade_semana5.py`. Esse comando copia a Bronze para um diretório privado de validação e executa sem Prata/Ouro anteriores e sem histórico Git. Não muda as entradas originais. Para montar a distribuição após validação: `python src/montar_pacote_semana5.py`.

Para explorar o pacote sem os dados originais, instalar `requirements.txt` e abrir os notebooks 02 e 03, que leem os agregados distribuídos. O notebook 01 e o recálculo completo precisam do data room autorizado. As bases antigas de segmentação são opcionais, usadas somente na comparação de impacto.

Depois de atualizar os HTML, regenerar e revisar os PDFs via Playwright (`node src/verificar_html_semana5.cjs --pdf`) ou diretamente via Microsoft Edge headless (`msedge --headless --no-pdf-header-footer --print-to-pdf=...`). Conferir 6 páginas A4 no relatório executivo e 5 slides paisagem no mini deck. O pipeline Python não atualiza PDFs sozinho.

## Estrutura
Bronze é imutável. Prata contém limpeza; Ouro contém análises por cliente; `saidas/semana5_consolidada/tabelas/` contém agregados autoritativos. `src/` implementa, `notebooks/` explica e demonstra, `decisoes/` registra escolhas. Trabalhar na dev; main só mediante autorização de merge.

As versões anteriores em `saidas/historico_antes_adr020/` e as tabelas de propostas k=4/k=3 da base inteira são históricas e não entram no pacote de entrega atual. Não publicar dados individuais, GPS, textos ou logs privados por simples cópia da pasta do projeto. Os dados do case são fictícios, mas o projeto mantém a separação entre análise e pacote público.

> **Nota sobre armazenamento fora de banco de dados ([ADR 014](decisoes/014-arquitetura-medalhao-dados.md)):** O grupo tem consciência de que, em um cenário produtivo real, faria mais sentido gerenciar e consultar esses dados por meio de um banco de dados (relacional ou analítico/data warehouse). Entretanto, por se tratar de um case com fins de aprendizagem, optamos deliberadamente por manter os dados fora de um banco (em arquivos locais organizados na arquitetura medalhão) para simplificar o processo de configuração, execução e reprodutibilidade do projeto.

## Próxima etapa
Semana 10: classificação supervisionada, ganho marginal de texto/imagem, política de retenção e ROI, aplicação com GenAI. A Semana 5 não comprova efeito individual nem retorno de campanhas ainda não executadas.
