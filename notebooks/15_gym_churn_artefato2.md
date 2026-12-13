# 15 — Arquivo de 4.000 assinantes e Artefato 2: primeira leitura

> **Não usado no Board Deck.** Substituído em 08/12/2026 pelo notebook 16, na base completa do case. Mantido como histórico.

**Autora:** Lorena, com apoio de IA (Claude Code) · **Data:** 08/12/2026 · **Status:** rascunho para discussão
**Código:** [`src/analise_gym_churn_artefato2.py`](../src/analise_gym_churn_artefato2.py) · **Tabelas:** `saidas/artefato2/tabelas/`

## Pergunta
O que o arquivo `gym_churn_us` (Aula 5 de Negócios) permite afirmar nos slides 2, 4 e 5 do Board Deck, e como ele conversa com o data room usado pela Tecnologia?

## Conferência
4.000 linhas, 1.061 cancelamentos (26,5%), sem nulos nem duplicatas. O "novato sem desafio" do professor se reproduz: 644 clientes, churn de 80,3% contra 16,2%, 48,7% de todo o churn. O arquivo não tem ID: o cliente é identificado pela linha da planilha.

## Regras
- Fora por vazamento (Aula 5): `Avg_class_frequency_current_month` e `Month_to_end_contract`.
- Idade e gênero descrevem, mas não entram no modelo de referência.
- Score sempre fora da amostra (validação cruzada em 10 partes).
- Escala para o case: saídas e permanências são reponderadas de 26,5% para 10,2% antes de multiplicar por 27.901.

## Partição da base, sem sobreposição

| Grupo | n | % base | Churn | % do churn |
|---|---:|---:|---:|---:|
| Novato mensal sem desafio (até 1 mês) | 644 | 16,1% | 80,3% | 48,7% |
| Novato mensal com desafio (até 1 mês) | 299 | 7,5% | 67,2% | 18,9% |
| Demais até 2 meses | 997 | 24,9% | 25,7% | 24,1% |
| Estabelecido (3+ meses) | 1.908 | 47,7% | 4,5% | 8,0% |
| Veterano que quase não treina (6+ meses, < 1 sessão/semana) | 152 | 3,8% | 1,3% | 0,2% |

## Modelo de referência (não é o modelo da Tecnologia)
Logística sem vazamento e sem demografia: ROC-AUC 0,939. Com as colunas de vazamento: 0,977.

| Corte | Precisão no arquivo | Recall | Alcançados na escala do case | Precisão na escala do case |
|---:|---:|---:|---:|---:|
| 0,40 | 72,7% | 82,8% | 5.168 | 45,6% |
| 0,55 | 79,2% | 73,7% | 3.845 | 54,6% |
| 0,70 | 85,7% | 56,5% | 2.459 | 65,3% |

Multiplicar a % do arquivo direto por 27.901 superestima os alcançados (6.885 no corte 0,55), porque o arquivo tem 2,6 vezes o churn do case.

## A meta de 6,0% diante da taxa de reversão
Cancelamentos por mês no case: 27.901 × 10,2% ≈ 2.846. Chegar a 6,0% exige evitar ~1.172 por mês, ou 41% de todos, mesmo com recall de 100%. Com a reversão de 25% (topo da faixa do Caminho A):

| Corte | Evitados/mês | Churn resultante | LTV/CAC (se LTV ∝ 1/churn) |
|---:|---:|---:|---:|
| 0,55 | ~524 | 8,3% | 2,48 |
| 0,20 | ~658 | 7,8% | 2,63 |

Nos dois casos, abaixo do piso de 3,0.

## Taxa de reversão com dado do próprio grupo
Campanha randomizada de 10/08 no data room, plano mensal, expiração em 30 dias (`campanha.csv`, família exploratória): controle 8,19%; cupom 6,20% (redução relativa de ~24%); desafio 7,35% (~10%). O IC do desafio inclui zero e o cupom perde significância após a correção. Serve como premissa declarada, não como efeito comprovado.

## Limitações
- O arquivo é uma foto sem datas. Tempo de casa baixo pode ser consequência de ter saído, então o AUC não é desempenho prospectivo.
- O arquivo não é amostra da base do case; a escala é ordem de grandeza.
- Desafio pode ser seleção, não causa.
- O modelo da Tecnologia usa outra base (14.032 ativos em 31/07, saída de 10,5% em 60 dias). Scores e cortes das duas bases não são comparáveis.
