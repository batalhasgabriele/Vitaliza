# ADR 028 — Simulador de retenção local

- Data 13/12/2026
- Autor Codex a pedido de Igor
- Branch dev
- Status Implementação local. Critérios de negócio em discussão.

## Contexto
O grupo precisa testar a integração sem publicar o app.

## Decisão
Executar Streamlit em 127.0.0.1 com modelo e carteira locais. A regressão logística ficou próxima do boosting no teste de julho e permite mostrar contribuições por cliente. A opção de IA externa vem desabilitada.

O protótipo usa Gemini por solicitação explícita, com chave de sessão ou variável de ambiente. A avaliação separa a carteira total do público de prevenção antes de aplicar o corte.

## Consequências
O aplicativo depende do preparo local. O corte e a proposta de intervenção são experimentais. A avaliação histórica indica superestimação média de risco. Ver [reprodução](../notebooks/17_app_local.md).
