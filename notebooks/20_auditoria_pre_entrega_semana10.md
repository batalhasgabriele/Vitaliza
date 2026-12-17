# Semana 10 | Auditoria pré-entrega do G09

> Registro histórico anterior à consolidação. Para a situação atual, consulte o [plano da Semana 10](../docs/plano_entrega_semana10.md) e o [registro 21](21_fechamento_semana10_v1.md).

**17/12/2026 · dev em 7ed04ac · análise interna de Codex.** Este registro não representa deliberação do grupo ou avaliação oficial. Manter fora da pasta pública.

## Parecer

O material reúne os dois artefatos centrais. O ZIP local de 14/12 abre e tem uma versão funcional da demonstração, mas está desatualizado em relação à dev de 15/12. A nova versão requer sincronização antes de ser entregue. Não sobrescrever a última cópia funcional em uma tentativa de empacotamento.

## O que vale para o G09

- [Guia de Projeto](<../instrucoes-case/[Inteli MBA] Guia de Projeto - Entrega de Artefatos - Módulo 2 (2026.2B).pdf>), páginas 4–7, 10, 12 e 13. Prazo geral de 20/12 às 23h59, submissão individual com o link da pasta e arquivos públicos no Drive. Marimo é sugestão. Não há item separado por hospedagem ou API própria.
- [Roteiro de Negócios](<../materiais-aulas/Passo a passo · Board Deck Vitaliza (Artefato 2)v2.docx>) e aulas 7–9 indicam 18/12. Considerar 18/12 como meta de segurança até conferir a atividade da turma. Entregar HTML ou PPT de seis slides. Incluir o PDF como cópia auxiliar.
- [Feedback direto do professor Fábio](../feedback-professores/feedback_negocios.md) pede exclusivamente o case v1. Manter os 14.753 ativos e o orçamento mensal de R$ 40 mil. Não importar os R$ 600 mil ou os números de aquisição da v2. Registrar a exceção na nota de fontes. A diferença de abril já aparece no slide 1.
- [Feedback de Tecnologia](../feedback-professores/feedback_tech.md) pede linguagem executiva, revisão entre pares e decisão do grupo. O [plano interno](../docs/plano_entrega_semana10.md) marca etapas 5 a 8 pendentes. O plano é um controle interno, não uma nova rubrica.

## Evidência por critério

| Critério | O que sustenta a avaliação | Ponto a fechar |
|---|---|---|
| Estratégia · 40% de Negócios | Escolha de B em piloto, corte, hipóteses por perfil, público de 1.963 e controle. | Slide 2 precisa do churn histórico por perfil e da mudança após o feedback. No 3, comparar alternativas no mesmo horizonte. No 4, incluir o registro de 24/11 e a calibração de 26/11. |
| ROI · 40% de Negócios | A planilha local preserva fórmulas, três cenários, IA, payback e sensibilidade. | Entregar a planilha consolidada de quatro abas descrita no plano. Diferenciar custo evitado, custo efetivamente pago e hipótese de reversão. Ajustar as referências do deck após trocar a planilha. |
| Alinhamento · 20% de Negócios | D001 liga o score ao convite para atividade externa. | Completar com três clientes da base identificados por códigos anônimos e captura do app para um deles. |
| Modelo · 40% de Tecnologia | No notebook atual há comparação temporal, árvore rasa e profunda, regressão, ensembles, rede, custo de erros, TreeSHAP e análise dos dados não estruturados. | Restaurar agregados. O desempenho de julho participou da seleção. Não apresentá-lo como teste externo. |
| Integração · 40% de Tecnologia | Contexto dinâmico, regras de conteúdo, revisão humana e exemplo por perfil. | Alinhar o JSON gerado, a captura, a telemetria e a versão do código. Testar uma chamada no ambiente de apresentação. |
| Adequação · 20% de Tecnologia | Fila e ficha integradas, opção sem disparo, seis exemplos sintéticos. | Recriar em pasta limpa e validar com um colega a partir do ZIP, sem depender de configurações locais. |

## Verificação executada

1. Comparei o conteúdo do ZIP e da dev. Entre os arquivos alterados estão app/app.py, app/gemini.py, notebooks 17 e 18 e src/amostra_ia.py. A pasta saidas/semana10 está ignorada pelo Git. Um pull da dev não traz os artefatos gerados.
2. Em cópias temporárias, as seis células de código do notebook antigo rodaram e o app do ZIP abriu com ROI de 54,6%. O notebook novo tem oito células de código. A execução local para no bloco 4B por ausência de escada_modelos_treino_teste.csv. A nova montagem do arquivo para em validacao_extracao_ia.csv. O script abre o ZIP de destino em modo de escrita antes de verificar todos os arquivos.
3. Há 12 arquivos exigidos pelo empacotador e ausentes nesta cópia. Oito saídas de src/experimentos_aula5_8.py, dois CSVs da avaliação de IA e duas figuras do notebook. Para recuperar a medição original, buscar os agregados na máquina da execução de 15/12. Não copiar os textos brutos, mapas individuais ou credenciais para a entrega.
4. A saída salva no bloco 5 documenta 48 itens. O arquivo local de revisão ainda tem 48 campos humanos vazios. Não concluir que o grupo precisa refazer uma avaliação já documentada. O anexo antigo precisa refletir a evidência atual, com 12 exemplos por fonte e ressalva de que o prompt de posts foi ajustado na própria amostra.
5. O JSON local tem chaves D001, D004 e D006. O novo gerador financeiro espera casos e telemetria por chamada. A planilha local tem somente a aba Piloto. O gerador também usa uplift_robustez.csv, que não consta da lista de arquivos do ZIP. Manter a planilha pronta e documentar as dependências de reconstrução que requerem ambiente autorizado.
6. Passaram os 15 testes de API, credenciais e proteção das mensagens. Não houve nova chamada paga ao Gemini. Não validei a submissão na Adalove ou a pasta pública final.

## Três registros conferidos no modelo local

Os códigos V são pseudônimos posicionais da carteira local, diferentes dos identificadores originais. Manter a correspondência sob acesso restrito. Para apresentação aberta, preferir aliases de estudo e informar que os casos são derivados da base. Se o professor exigir os IDs originais, combinar conferência em ambiente restrito.

| Código local | Perfil | Score | Corte de 20% | Ação |
|---|---|---:|---|---|
| V05196 | Atleta ao Ar Livre | 25,27% | Acima | Mensal ligado. Candidato ao sorteio e à demonstração do convite. |
| V03731 | Praticante Indoor Regular | 13,07% | Abaixo | Monitoramento sem push. |
| V02809 | Hábito Fraco | 0,49% | Abaixo | Anual fora do piloto mensal. |

## Defesa em reunião

Em julho o piloto alcançaria 327 de 612 perdas, precisão de 17,5% e recall de 53,4%. O recorte indoor concentrou 152 das 285 perdas omitidas. Para comparar churn por perfil, usar uma mesma coorte, janela e denominador. Não confundir churn com recall ou proporção da fila.

Com 2 p.p. de ganho e 981 tratados, o saldo de três meses é de R$ 656,46. Com dois meses, fica em R$ 36,97. Com um, cai para −R$ 582,51. A duração é uma hipótese. O teste detecta aproximadamente 4,81 p.p. com as premissas de poder adotadas. Preparar uma nova onda se inconclusivo e não declarar ausência de efeito. Comparar também com 15% e 25%. O corte de 20% é uma escolha operacional, não um ótimo econômico demonstrado.

## Ordem de fechamento

1. Localizar a versão mais recente dos agregados compartilháveis e da planilha. Guardar uma cópia do ZIP antigo e gerar o candidato em ambiente separado.
2. Usar registros reais do grupo para a frase de 24/11, o corte antes e depois de 26/11 e a mudança de persona. Não reconstruir citações de memória como se fossem atas.
3. Completar A com 5 a 8 decisões datadas, alternativas, responsáveis, evidência e uma mudança. Completar B com ferramenta, finalidade, trecho sugerido, decisão humana e motivo. Revisar com quem não escreveu.
4. Validar os seis slides, anexos, planilha, execução limpa do notebook, três exemplos do arquivo e app. Testar o link da pasta sem login. Submeter individualmente no prazo confirmado pela instituição.
