# ADR 029 — XGBoost para ordenar o piloto local

13/12/2026 · Autor Codex a pedido de Igor · Branch dev · Implementada localmente, sujeita à revisão do grupo.

## Contexto e escolha

O objetivo é ordenar mensalistas com renovação ligada para análise. O XGBoost liderou em precisão média (AP) nas duas janelas entre cinco candidatos. O [método e as limitações](../notebooks/17_app_local.md) documentam o empate na fila de 300 e a vantagem da logística no erro probabilístico. Esta escolha atualiza a ADR 028 quanto ao estimador.

## Consequências

Usamos contribuições locais TreeSHAP na margem do modelo. Manter a logística como referência. Validar em período independente e calibrar antes de utilizar probabilidades no ROI. Não houve alteração na política de intervenção.
