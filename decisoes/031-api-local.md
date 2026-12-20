# ADR 031 — Ficha integrada e API local

- **Data** 13/12/2026
- **Autor** Codex a pedido de Igor
- **Branch** dev
- **Status** Implementada localmente

## Contexto
Selecionar uma linha mantinha a análise em outra aba, fora do campo de visão. A fila geral destacava sobretudo renovações desligadas.

## Decisão
Exibir fila e ficha juntas, iniciar em Prevenção e separar Recuperação, Monitoramento e Todos. Manter retorno e validação em painéis expansíveis. UI e API carregam o mesmo XGBoost congelado em modelo.joblib e usam app/motor.py. Cada processo calcula o SHA-256 para verificar a versão. A API escuta apenas em 127.0.0.1. A consulta não aciona o Gemini.

## Alternativas e consequências
Depender de um serviço para abrir a interface exigiria dois processos sempre ativos. O módulo compartilhado permite uso independente. Reiniciar ambos após trocar o modelo ou a carteira. Não houve retreino ou alteração na regra do piloto. Para uso em rede seriam necessários controles de acesso. Carregar apenas arquivos joblib de origem confiável.
