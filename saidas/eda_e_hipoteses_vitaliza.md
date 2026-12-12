# EDA — interpretação consolidada, ADR 020

O relatório antigo foi arquivado em historico_antes_adr020. As alegações de sobrevivência, "comprovação" de causalidade e efeitos protetores foram retiradas.

## Comparação justa de planos (mesma exposição contratual)
`semana5_consolidada/tabelas/comparacao_planos_justa.csv` substitui a comparação enviesada de expiração em 90 dias por três lentes comparáveis: horizonte de 1 ano completo (375 dias), perda por vencimento/ciclo em 2026 e decisão de saída (opt-out ou expiração) em 90 dias.

> **Nota sobre o horizonte de 375 dias:** o plano anual vence no dia 365, mas 92 perdas ligadas ao próprio 1º vencimento (`57` falhas de pagamento após carência/retentativas e `35` reembolsos na janela de 7 dias, com pico no dia 372) só são efetivadas entre os dias 366 e 375. Adotar `375d` (`365 + 10d`) evita subestimar o churn anual em `0,8 p.p.` (`34,8%` em 365d vs. `35,6%` em 375d), sem alterar a conclusão estratégica.

![Comparação justa Mensal × Anual](semana5_consolidada/comparacao_planos_justa.png)

## Pesquisa
As categorias de canal/resposta são mutuamente exclusivas. Cancelamento involuntário é outra dimensão, não uma fatia adicional da mesma pizza. A janela junho–setembro corresponde ao período de existência da pesquisa.

![Cobertura](ponto_cego_cancelamentos.png)

## Associação não é previsão
As AUCs retrospectivas antigas não são desempenho prospectivo; seus atributos têm janelas condicionadas ao desfecho e cobertura desigual. Não devem alimentar a previsão da Semana 10 sem reconstrução temporal. A análise vigente mede cinco atributos antes do seguimento em coortes comuns, conforme `notebooks/12_consolidacao_semana5.md`.

## Hipóteses
Formação de hábito, continuidade de objetivos e relevância de conteúdo permanecem hipóteses. Nenhuma é "comprovada" por AUC, diferença descritiva ou comparação por duração. Declaração de não significância tampouco é equivalência.

## Evidências vigentes
[Relatório de negócios](customer_segmentation_report_semana5.md) · [Mini deck](mini_deck_eda_semana5.md) · [Marcos](eda_etapa3_marcos_2026.md).
