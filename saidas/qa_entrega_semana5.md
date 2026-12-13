# QA e impacto — Semana 5 consolidada

> Documento principal único em [`resolucao_case_vitaliza_semana5.md`](resolucao_case_vitaliza_semana5.md).

## Resultado
Entrega consolidada na `dev` (ADR 020 + ADR 025 + ADR 027). Relatório executivo de 6 páginas (`relatorio_executivo.html`/`.pdf`), mini deck de 5 slides (`mini_deck.html`/`.pdf`) e fontes Markdown gerados em linguagem de negócio a partir dos mesmos agregados.

## O que mudou nos resultados
População atual: **14,753 pagantes ativos únicos**. População preservada frente à base antiga; ARI versus 16 atributos: **0.858**.

| persona                   |   proposta_11nov |   consolidada_84d_adr027 |   diferenca |
|:--------------------------|-----------------:|-------------------------:|------------:|
| Atleta ao Ar Livre        |             7514 |                     6928 |        -586 |
| Praticante Indoor Regular |             5419 |                     5253 |        -166 |
| Hábito Fraco              |             1820 |                     2572 |         752 |

## Controles executados
- Pipeline reprodutível Bronze → Prata → EDA (`eda_carteira_kmeans.py`) → consolidação (`consolidar_semana5.py`) → auditoria (`auditar_divergencias_semana5.py`) → documentação (`atualizar_documentacao_semana5.py`).
- Os 14 hashes Bronze foram preservados; dados em nível de indivíduo mantidos fora do Git ([ADR 002](../decisoes/002-governanca-seguranca-repositorio.md), [ADR 026](../decisoes/026-preservacao-historico-git-sem-filter-repo.md)).
- Suíte de testes automatizados (`pytest`): 36 testes cobrindo estados, janela sem vazamento, `USR-008`, EDA 84d, imputação neutra de inativos, bootstrap (`n >= 50`), robustez por escalonadores, caracterização externa sem PII e comparação justa de planos.
- PDFs reexportados e inspecionados (6 páginas A4 no relatório executivo; 5 slides paisagem no mini deck).

## Resultados estatísticos (ADR 027)
- **Seleção de `k` (`k = 2..8`):** `k = 3` é ótimo global — Silhueta **0.617**, Davies-Bouldin **0.596**.
- **Robustez:** bootstrap com refit completo (`n = 50`): ARI médio **0.9986** (mínimo **0.9916**); `RobustScaler` ARI 0,962; `MinMaxScaler` ARI 0,948; 10 sementes ARI 1,000.
- **Coortes históricas e planos:** inversão maio × julho e comparação justa Mensal × Anual em três lentes (`comparacao_planos_justa.csv`).
- **Campanha de agosto (ITT 30d):** controle 5,48%, cupom 4,64%, desafio 5,18% e conteúdo 6,13% (nenhum contraste significativo após Bonferroni).

## Auditorias fechadas na Etapa 2 (`auditoria_divergencias.json`)
- **`USR-008` (e-mails duplicados):** 959 pares (1.918 contas) sinalizados na Prata com `flag_email_duplicado` e `id_pessoa_canonico`; **0 pares com ambas as contas ativas em 30/09/2026** (impacto zero nos 14.753 ativos).
- **`REC-021` (abril e renovação):** abril reconciliado (`1.160` UTC − `3` + `1` = `1.158`, idêntico a `data_fim`, diferença de `0,028 p.p.` vs. `1.154` do enunciado; ambos `8,1%`); nas 5 divergências de renovação (`0,03%` dos ativos), 5 de 5 renovaram normalmente após o último desligamento.
- **`USO-005`:** registrada no catálogo de limpeza a omissão de treinos de relógios em `uso_mensal`.

## Governança da entrega
Não copiar dados individuais (`dados/`) nem a pasta histórica (`saidas/historico_antes_adr020/`) para o pacote público. Começar por [`../README.md`](../README.md) e [`resolucao_case_vitaliza_semana5.md`](resolucao_case_vitaliza_semana5.md).
