# Protocolos de avaliação da IA generativa · Semana 10

20/12/2026 · case v1 · dev · nenhuma etapa abaixo envia dados da carteira a serviço externo sem autorização

## 1. Qualidade das mensagens do Gemini (antes da onda 1)

**Estado atual.** `src/avaliar_mensagens.py` aplica as regras do app às 12 mensagens salvas de seis chamadas com perfis fictícios e grava `saidas/semana10/avaliacao_mensagens.csv`. Resultado: 9 utilizáveis, 3 barradas por citar novidade de catálogo (D004 A duas vezes e D006 A), custo de R$ 0,0068 nas seis chamadas e R$ 0,00075 por mensagem utilizável. É pré-avaliação automática; não substitui a leitura humana.

**Amostra.** 50 mensagens: 20 Atleta, 20 Indoor e 10 Hábito Fraco, geradas pelo app a partir de briefings da fila (com autorização de tratamento) ou de perfis fictícios equivalentes. Registrar também as tentativas rejeitadas, que entram no custo.

**Dois revisores independentes**, sem ver a nota do outro, preenchem as colunas `humano_*` do CSV:

| Critério | Escala | Meta para seguir |
|---|---|---|
| Aderência ao perfil | 1 a 5 | média ≥ 4 |
| Coerência com o comportamento observado | 1 a 5 | média ≥ 4 |
| Sem informação inventada (catálogo, preferência, histórico) | sim/não | 100% "sim" nas aprovadas |
| Tom adequado | 1 a 5 | média ≥ 4 |
| Aprovada sem edição | sim/não | ≥ 70% |
| Segundos de revisão | cronômetro do app | mediana ≤ 44 s (capacidade do corte de 20%) |

Concordância: percentual de acordo e kappa de Cohen no critério "sem informação inventada". Divergências vão a um terceiro integrante. Se a mediana de revisão passar de 44 s, reduzir o lote e recalcular custo e poder antes da onda 1.

## 2. Extração de texto e imagem (objetivo 5 do case)

**Estado atual.** 48 itens, 12 por fonte. IA: 100% em onboarding e suporte, 91,7% em mapas e 16,7% em posts; regras: 83,3% a 91,7%. O prompt dos posts foi ajustado nos mesmos itens, o que não prova generalização. O classificador final não usa atributos extraídos pelo Gemini.

**Próxima rodada.**
1. Amostra independente de cerca de 200 itens, estratificada por fonte, sorteada fora dos 48 já vistos.
2. Rótulo humano de dois integrantes antes de ver a saída da IA.
3. Duas rodadas de extração com a mesma instrução, para medir consistência.
4. Comparar regras, IA e rótulo humano: precisão, recall e custo em reais por item.
5. Treinar o classificador com e sem os atributos extraídos em março e maio e comparar em julho (AP e perdas nos 981 da fila), com intervalo por bootstrap.
6. Reportar o custo incremental por ponto de AP e por perda adicional identificada.

Mapas sem histórico suficiente continuam como limitação documentada.
