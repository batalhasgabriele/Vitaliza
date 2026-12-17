# Vitaliza | Simulador local de retenção

Abra **Iniciar Vitaliza.cmd** (inicia em modo `--server.headless true`, evitando o pedido de e-mail do Streamlit em máquinas limpas, e abre automaticamente o navegador; caso não abra sozinho, acesse **http://localhost:8501**). A tela principal abre em **Prevenção**. Clique na linha para atualizar a ficha ao lado ou abaixo em telas estreitas. O primeiro assinante aparece por padrão. Use Todos para buscar qualquer código. Limpe a busca ao trocar de fila. Apenas Prevenção habilita a geração de duas mensagens pelo Gemini. Retorno e validação ficam abaixo da fila.

## API local de previsão

Na raiz do projeto, com dependências instaladas, abra **Iniciar API.cmd** ou execute `python -m uvicorn app.api:api --host 127.0.0.1 --port 8000 --no-access-log`. Abra [a documentação interativa](http://127.0.0.1:8000/docs). Em cada rota, escolha Try it out e Execute. A API funciona sem o Streamlit e sem chave Gemini. O botão na ficha requer o servidor local ligado.

- GET /saude mostra a versão SHA-256 do modelo.
- GET /v1/assinantes/V08667 consulta a carteira local. No ZIP use D001. O parâmetro opcional corte=0.20 corresponde a 20%.
- POST /v1/prever recebe os 12 atributos na ordem definida pelo motor, independentemente da ordem das chaves JSON. Requer apenas o modelo e o código. Exemplo fictício em PowerShell

```powershell
$dados = @{
  mensal=1
  tempo_casa_meses=3.0
  anual_vence_60d=0
  treinos_mes=5.0
  regularidade=0.4
  n_modalidades=2
  pct_ar_livre=0.9
  dias_sem_treinar=15
  queda_uso=1
  loja=1
  renovacao_desligada=0
  desligada_e_vence_60d=0
}
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/v1/prever -ContentType application/json -Body ($dados | ConvertTo-Json)
```

Indicadores usam 0 ou 1. Regularidade e proporção ao ar livre vão de 0 a 1. Dias sem treinar têm teto de 84. Para novas carteiras, reproduza a engenharia de atributos de src/modelo_referencia_artefato2.py. O retorno contém score de 0 a 1, horizonte em dias, corte, ação e sinais explicativos. Código ausente retorna 404. Entrada inválida retorna 422. A configuração padrão se restringe à máquina local. Para exigir credenciais, defina VITALIZA_KEY_HASHES no ambiente do processo com os hashes SHA-256 das chaves individuais separados por vírgulas e reinicie. O Postman envia a chave original no cabeçalho X-API-Key. Em Cloud Run, a falta de hashes bloqueia a inicialização. A chave do Gemini nunca autentica a API de previsão.

## Três formas de ler uma mensagem

**Demonstração pública.** O ZIP inclui seis perfis D001 a D006. O app carrega o XGBoost em `dados/processados/ouro/app/modelo.joblib`. Sem chave, os perfis elegíveis mostram duas opções gravadas no Gemini. Para aparecer, o hash do modelo e o briefing precisam corresponder ao exemplo. D001_VET é um contrafactual sintético no arquivo de exemplos, fora da lista de seis.

**Geração na sessão.** O botão chama Gemini 3.1 Flash-Lite com perfil, score arredondado, plano, três sinais, estágio, variedade, ritmo e queda de uso. O segmento orienta tom e convite. O aplicativo verifica formato, duplicata, desconto, exposição de rótulo e algumas suposições indevidas. A revisão humana confere o sentido da mensagem. Evite enviar dados da carteira a serviços externos. Use a demonstração fictícia para a chamada ao vivo.

**Carteira local.** Uma prévia baseada em regras seleciona um convite por perfil e queda de uso. Funciona sem sair da máquina e tem identificação própria. V05196, V03731 e V02809 são códigos da carteira autorizada de setembro. A demonstração não tem a tabela que relaciona posições e assinantes.

## Conferir a decisão

O score ordena a fila. A política exclui de prevenção os planos anuais e as renovações desligadas. O simulador usa margem e totais históricos de todos os perfis no corte escolhido, mesmo quando a ficha está filtrada. Em 20% há 981 tratados projetados em uma fila de 1.963. Os 12 meses da simulação de escala não fazem parte do retorno do piloto.

O Streamlit e o FastAPI compartilham `app/motor.py`. O primeiro atende a operação e o segundo permite consultar o mesmo modelo com o Postman. Ambos funcionam localmente. Nenhum deles precisa treinar ao abrir. Trocar o arquivo do modelo exige revalidar a carteira, as medições e os exemplos.

## Seleção do XGBoost no case v1

Execute `python src/avaliar_modelos.py` para gerar a [comparação completa](../saidas/artefato2/base_completa/comparacao_temporal.csv). Março prevê maio, depois março e maio preveem julho. São 12 variáveis iguais e treino na carteira completa. A avaliação principal restringe a fila a mensais com renovação ligada antes de qualquer corte. Em maio houve 947 perdas em 5.686, em julho 612 em 5.509.

Escolhemos a [precisão média (AP)](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html) com peso igual por mês porque o volume de contatos é variável. Ela pondera a precisão ao longo da fila pelos ganhos de cobertura. Quanto maior, melhor. O Brier mede o erro quadrático das probabilidades, quanto menor, melhor.

| Modelo | AP maio | AP julho | AP média | Perdas no top 300 maio / julho |
|---|---:|---:|---:|---:|
| XGBoost | 0,2604 | 0,1976 | 0,2290 | 107 / 76 |
| Logística | 0,2569 | 0,1928 | 0,2248 | 102 / 81 |
| Random Forest | 0,2589 | 0,1885 | 0,2237 | 100 / 74 |
| Rede MLP | 0,2515 | 0,1955 | 0,2235 | 101 / 77 |
| HistGradientBoosting | 0,2502 | 0,1957 | 0,2230 | 98 / 80 |

Random Forest combina 300 árvores com mínimo de 20 exemplos por folha. A rede usa dados padronizados, camadas de 32 e 16 neurônios e parada antecipada interna ao treino. Uma configuração por algoritmo, semente 42 nos modelos aleatórios. O ganho de AP do XGBoost sobre a logística tem IC de 95% de −0,0124 a +0,0198 em maio e −0,0124 a +0,0215 em julho (1.000 reamostragens pareadas por janela com modelos fixos). A liderança é pequena. O Brier da logística foi melhor em ambas. A fila de 300 é ilustrativa e pode repetir pessoas entre meses.

Em julho, XGBoost obteve AUC geral de 0,923, de 0,820 com renovação ligada e de 0,650 no piloto. No piloto estimou 18,65% em média para 11,11% observado. A seleção reutilizou julho, portanto falta validação independente. O app explica os três maiores efeitos TreeSHAP em valor absoluto sobre a margem, sem interpretação causal. O score ordena risco e não mede efeito de contato.

Para testar a integração com perfis fictícios, abra **Iniciar Demonstracao.cmd** e siga [o roteiro do Gemini](../saidas/semana10/04_Validar_Gemini.md). A demonstração utiliza a porta 8503 e não altera a carteira do projeto.
