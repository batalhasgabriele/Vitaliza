# Semana 10 | Revisão interna antes da publicação

> Registro histórico anterior à consolidação. Para a situação atual, consulte o [plano da Semana 10](../docs/plano_entrega_semana10.md) e o [registro 21](21_fechamento_semana10_v1.md).

13/12/2026 · dev · revisão de Codex a pedido de Igor. Esta análise não constitui aprovação do grupo, nota prevista ou documento a incluir no ZIP.

## O que precisa ser demonstrado

No Guia de Projeto em instrucoes-case, as páginas 4, 5 e 7 tratam da entrega, a 10 identifica os dois artefatos e as páginas 12 e 13 distinguem o nível excepcional. O enunciado v1, páginas 5 a 7, detalha o método. Ver também [Negócios](../feedback-professores/feedback_negocios.md) e [Tecnologia](../feedback-professores/feedback_tech.md). A rubrica não reserva pontos para uma nuvem, uma API própria ou um framework específico.

| Trilha e peso | Evidência atual | Como fechar a lacuna |
|---|---|---|
| Negócios · Estratégia 40% | Slides 2 a 4, três perfis, proposta B, 1.963 mensais com renovação ligada no corte, controle e hipótese por perfil | Mostrar quem recebe, quem espera e quem fica fora. Explicar por que testar 20% com push. A fila é de setembro, a precisão é de julho. Explicitar como o piloto de B difere da implantação completa. |
| Negócios · ROI 40% | Planilha Piloto, linhas 6 a 45. Receita líquida, custo de servir, equipe, tokens, controle e equilíbrio | Defender os meses adicionais com histórico ou assumir faixa. Atualizar custos de infraestrutura e revisão, medir margem por perfil se houver mix diferente. Comparar A e B no mesmo horizonte ou declarar a informação ausente para A. |
| Negócios · Alinhamento 20% | Slide 5 usa prévia local V05196. O anexo registra geração real de D006 com prompt anterior | Escolher um caso sintético reproduzível do começo ao fim. Mostrar score, explicação, decisão, briefing e resposta real revisada no mesmo caso. |
| Tecnologia · Modelo 40% | Notebook 18, cortes.csv e motor.py. Validação temporal, AP, AUC, erros, explicações individuais | Detalhar onde o modelo erra em julho por perfil, contribuição global e como um falso positivo muda a decisão. Julho participou da seleção. Não alegar validação independente em novembro. |
| Tecnologia · Integração 40% | app/app.py e gemini.py usam perfil, score, sinais, queda e convite | Conferir uma saída por perfil com o prompt atual, incluindo recusa de mensagem inadequada. O caso pede comparar extração com referência humana. Dos 48 itens locais, nenhum rotulado. Medir custo, acerto e ganho incremental separadamente. |
| Tecnologia · Adequação 20% | Ficha, filtros, simulação, FastAPI, ZIP sintético e modelo congelado | Testar com outro integrante sem ambiente de desenvolvimento, incluindo falha da API. Garantir acesso da banca sem expor a carteira. |

## Checagens que podem mudar a decisão

- Planilha 02_ROI.xlsx. Mantendo ganho de 2 p.p., saldo = C30 × C18 × (C15 − C16) × meses − C6. Para um, dois e três meses, respectivamente, −R$ 582,51, +R$ 36,97 e +R$ 656,46. Dois meses deixam pouca margem para custos adicionais. O LTV incremental de três meses é uma hipótese, não uma medição de vida inteira. O caso-base usa C22 igual a zero.
- A amostra de 981 e 982, com referência de perdas de 17,54%, tem efeito mínimo detectável aproximado de 4,81 p.p. sob alfa bilateral de 5% e poder de 80%. Não prometer validar 2 p.p. em uma onda. Não extrapolar o efeito exploratório de agosto em 51 dias para o novo público em 60 dias.
- Definição de alvo em src/modelo_referencia_artefato2.py. Estar sem acesso em D+60 difere de ter ao menos uma interrupção até D+60. Explicitar como tratar quem retornou. O relógio da campanha começa no sorteio, separado da previsão de setembro.
- A orientação interna cita cinco personas. O guia oficial não fixa cinco na semana 10. Os três segmentos da análise e as cinco situações operacionais não são equivalentes. Mapear os exemplos de aula separadamente se necessário, sem inventar novos clusters.
- Analisar a amostra de entrada, posts, suporte e mapas com revisores humanos. Doze por fonte permitem diagnóstico inicial. Não treinar com imagens futuras, extrapolar para a carteira ou encaminhar texto identificável a uma API. Se o ganho de modelagem não for mensurável, declarar o limite.

## Roteiro para a banca

Recalculado com o modelo local sobre os seis perfis do ZIP, corte de 20%. D001, D004 e D006 representam prevenção nos três perfis, com 36,9%, 38,9% e 48,4%. D005 tem 99,7% e renovação desligada. Mostrar por que não recebe convite. D002 tem 16,4% e fica em monitoramento. Não apresentar scores como probabilidades calibradas.

A coleção do Postman atual fica fora do ZIP e usa V08667 por padrão. Se entregue, configurar D001, URL por variável e token vazio. Proteger o app e as rotas privadas antes do deploy. A interface e a FastAPI atuais importam o mesmo motor de forma independente. A consulta pelo link no navegador não anexa uma chave privada. Usar chamada autenticada pelo servidor se a interface passar a depender da API.

O grupo deve confirmar em revisão cruzada as escolhas, registrar autores, data, alternativas e divergências reais. Manter a apresentação em seis slides com linguagem de decisão e a ressalva das 1.154 versus 1.158 perdas em abril. Submissão individual até 20/12/2026 às 23h59 via link público da pasta do Drive na Adalove. Testar a pasta sem login e a demonstração como avaliador. Nenhuma chave, carteira real, texto livre, arquivo de revisão ou histórico privado deve acompanhar a entrega pública.
