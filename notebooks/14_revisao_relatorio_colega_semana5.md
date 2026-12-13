# Revisão do relatório executivo da colega — Semana 5

Documento examinado: `C:/Users/igorv/Downloads/Vitaliza — Semana 5.pdf`, sete páginas. Revisão de conteúdo e renderização; PDF original não alterado.

## Parecer
Estrutura adequada ao artefato de negócios: três personas, hipóteses, prioridades, gráficos e limitações. Boa hierarquia visual e matriz de hipóteses com critérios de refutação. Requer correção metodológica e reconciliação com a consolidação atual antes de integrar a entrega.

## Achados reproduzíveis
- Páginas 1/6: cerca de 100 saídas evitadas/mês é cenário com eficácia assumida de 20–30%, não efeito medido. `src/personas_k3_deck.py`, função de resumo, soma mecanismos que podem atingir as mesmas pessoas. A ressalva de rodapé não sustenta a promessa do título.
- Páginas 3/5: `taxa()` nesse script calcula saídas/pessoa-mês observado; não corresponde à probabilidade mensal nem ao churn oficial de perdas/ativos no início. A exposição antiga tem mínimo de um mês e exclui provisórios dessas taxas.
- Página 3: 7.514/5.419/1.820 pertencem à proposta anterior. Consolidação vigente: 6.797/5.109/2.847. Necessário escolher uma metodologia comum para relatório, código, mestre e deck; mudar só contagens não basta.
- Páginas 3–5: o percentual de aproximadamente 62% é saída entre pessoas classificadas com evento recente, conforme `perfil()`. Não demonstra que 62% de todas as saídas ocorreram perto do evento. Em `segmentacao_base_inteira.py`, a janela chamada ±60 é efetivamente de −60 a +30 dias e a referência é saída para cancelados ou corte para ativos. Datas extraídas ainda carecem de validação humana.
- Páginas 1/3: receita equivalente não é automaticamente receita em risco; receita mensal ×12 não é LTV; somar CAC não demonstra custo incremental de cada perda.
- Página 5: razão descritiva ≤1,2 não refuta por si só a hipótese sobre relógio. Formular mecanismos causais como hipóteses é adequado; apresentá-los como provados, não.
- Página 6: não contato pode ser regra operacional, mas não comprova que contato causaria churn. Não caracterizar os 760 como sleeping dogs identificados.
- Página 7: contas de custos de canais e descontos são coerentes com as premissas apresentadas, mas o total não é pior caso completo de CRM+IA: IA não foi estimada. Orçamento é complemento à Semana 5, não substitui sustentação analítica.

## Encaminhamento sugerido
Preservar design, cartões e matriz de hipóteses. Atualizar dados e denominadores, substituir impacto prometido por cenário explícito, revisar evidências de eventos, remover inferências de LTV/CAC e explicitar incerteza. Juntar ao código, EDA e mini deck de tecnologia; o relatório de negócios sozinho não substitui esses entregáveis. Não houve recálculo ou alteração dos artefatos oficiais nesta revisão.
