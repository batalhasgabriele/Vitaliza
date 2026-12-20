# ADR 028 — Simulador de retenção local

- Data 13/12/2026
- Autor Codex a pedido de Igor
- Branch dev
- Status Implementação local. Critérios de negócio em discussão.

## Contexto
O grupo precisa testar a integração sem publicar o app.

## Decisão
Executar **Streamlit** em `127.0.0.1` com modelo e carteira locais. Embora o Guia de Projeto sugira Marimo (deixando a escolha aberta), optamos por Streamlit por quatro razões de viabilidade corporativa: (1) ecossistema maduro de componentes interativos (`st.dataframe` com seleção de linha, abas/expanders e controle de estado de sessão para fluxo de revisão humana); (2) suporte nativo a testes automatizados de interface (`streamlit.testing.v1.AppTest`); (3) separação limpa entre camada de inferência (`app/motor.py`), interface operacional (`app/app.py`) e serviço REST (`app/api.py` em FastAPI); e (4) facilidade de empacotamento portátil no Windows e eventual deploy corporativo em contêiner privado.

A regressão logística ficou próxima do boosting no teste de julho e permanece como desafiante interpretável (ver ADR 029). A opção de IA externa vem desabilitada sem chave configurada.

O protótipo usa Gemini por solicitação explícita, com chave de sessão ou variável de ambiente. A avaliação separa a carteira total do público de prevenção antes de aplicar o corte.

## Consequências
O aplicativo depende do preparo local. O corte e a proposta de intervenção são experimentais. A avaliação histórica indica superestimação média de risco. Ver [reprodução](../notebooks/17_app_local.md).
