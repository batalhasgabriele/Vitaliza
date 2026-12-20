# ADR 033 · Fechamento da Semana 10 com o case v1

- **Data** 17/12/2026
- **Autor e responsável** Codex a pedido de Igor Oliveira
- **Branch** `dev`
- **Status** Regra de fonte definida por Igor. Implementação local. Proposta comercial pendente de revisão coletiva.

## 1. Contexto e motivação

O professor Fábio orientou o G09 a usar apenas o enunciado original da Vitaliza. Igor reafirmou essa escolha. O arquivo financeiro consultava uma análise de faixas de score de outro estimador. O pacote anterior também dependia de agregados e exemplos que não acompanhavam o código atualizado.

## 2. Decisão adotada

- Usar exclusivamente o case v1. Trabalhar com 14.753 pagantes, corte de 30/09/2026 e R$ 40.000 mensais. Preservar a diferença de abril, com 1.158 perdas nos eventos e 1.154 no enunciado.
- Manter o XGBoost congelado com 12 atributos. Na campanha de agosto, obter o score de 09/08 antes de cruzar com grupos e desfechos de 30/09. As faixas são fechadas à esquerda. Preservar o sinal do efeito e corrigir as nove comparações adicionais por Holm.
- Manter a proposta da ADR 030 de testar B no corte de 20%. Comparar A e B em uma onda e três meses de margem. Para A, usar o grupo web efetivamente encontrado dentro da fila e explicitar como hipóteses R$ 600 de implantação, dez cupons integrais e cinco saídas evitadas. Nenhuma reversão foi medida nessa tela.
- Manter a reserva de R$ 0,002035 de IA por tratado, agora expressa como 520 tokens de entrada e 160 de saída. A tarifa ponderada é a mesma. A reserva financeira não limita os tokens efetivos. O custo medido é uma projeção separada.
- Preservar a amostra de extração de 15/12 como evidência agregada. A API de redação foi conferida em perfis fictícios. Na captura da carteira, o aplicativo produz uma mensagem local por regra. A documentação identifica a origem de cada exemplo.
- Empacotar por lista explícita, validar antes de substituir o ZIP e excluir a carteira de origem, segredos e material de revisão interna. Os códigos posicionais dos três estudos de caso não são os identificadores originais.

## 3. Consequências e impacto

O modelo e as camadas de dados permanecem inalterados. O efeito retrospectivo de agosto na faixa a partir de 20% passa a refletir o XGBoost, com ganho de 6,97 pontos no desafio. A recomendação continua usando uma hipótese de 2 pontos. O saldo fica em R$ 656,46, condicionado a três meses extras. A análise não determina o efeito individual do push.

A aprovação de corte, orçamento, premissas e redação cabe ao grupo. O [painel de controle](../docs/plano_entrega_semana10.md) e o [registro de reprodução](../notebooks/21_fechamento_semana10_v1.md) identificam as verificações e dependências.