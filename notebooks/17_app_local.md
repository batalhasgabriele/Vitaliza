# Vitaliza | Simulador local de retenção

Abra **Iniciar Vitaliza.cmd** (inicia em modo `--server.headless true`, evitando o pedido de e-mail do Streamlit em máquinas limpas, e abre automaticamente o navegador; caso não abra sozinho, acesse **http://localhost:8501**). Para revisão humana offline da amostra, use **Iniciar Revisao.cmd** (**http://localhost:8502**). A tela principal abre em **Prevenção**. Clique na linha para atualizar a ficha ao lado ou abaixo em telas estreitas. O primeiro assinante aparece por padrão. Use Todos para buscar qualquer código. Limpe a busca ao trocar de fila. Apenas Prevenção habilita a geração de duas mensagens pelo Gemini. Retorno e validação ficam abaixo da fila.

## API local de previsão

Na raiz, com dependências instaladas, abra **Iniciar API.cmd** ou execute `python -m uvicorn app.api:api --host 127.0.0.1 --port 8000 --no-access-log`. Abra [a documentação interativa](http://127.0.0.1:8000/docs). Em cada rota, escolha Try it out e Execute. A API funciona sem o Streamlit e sem chave Gemini. O botão na ficha requer o servidor local ligado.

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

Indicadores usam 0 ou 1. Regularidade e proporção ao ar livre vão de 0 a 1. Dias sem treinar têm teto de 84. Para novas carteiras, reproduza a engenharia de atributos de src/modelo_referencia_artefato2.py. O retorno contém score de 0 a 1, horizonte em dias, corte, ação e sinais explicativos. Código ausente retorna 404. Entrada inválida retorna 422. Não há autenticação, mantenha o serviço restrito à máquina local.

O arquivo **dados/processados/ouro/app/modelo.joblib** guarda o classificador treinado. Só carregue arquivos confiáveis. Reinicie os processos após substituir a carteira ou o modelo e compare o SHA-256 no painel de validação e na API.

## Gemini, briefing de 7 campos e guardrails

Preencha `GEMINI_API_KEY=` no `.env` da raiz e atualize a página. Abra **Prevenção**, confira o briefing estruturado (7 campos da Aula 9: persona-alvo, dados comportamentais + score + sinais TreeSHAP, objetivo observável de 7 dias, tom adaptado ao perfil, canal/formato push, limite de 120 caracteres e restrições) e clique para gerar. Nenhum identificador pessoal ou código interno é enviado à API.

Após a resposta do `gemini-3.1-flash-lite`, `app/gemini.py` aplica validação programática (`validar_mensagens`) que recusa automaticamente textos fora do limite de 120 caracteres, variantes duplicadas ou violações de guardrails (descontos/cupons não autorizados, menção a score/churn/plano/rótulo interno de cluster ou termos invasivos de saúde/vigilância — LGPD Art. 11). Revise sempre o texto antes de usar; não há disparo automático. Na auditoria dos perfis sintéticos em Prevenção (`saidas/semana10/exemplos_gemini.json`, incluindo par comparativo `D001` recém-chegado × `D001_VET` veterano no mesmo segmento), o consumo real medido com o briefing comportamental enriquecido foi de **545 tokens médios por chamada (~R$ 0,001088/chamada, ou R$ 1,07 para 981 tratados)**; o simulador financeiro adota teto conservador de 400 entrada + 180 saída (~R$ 0,002035/tratado, R$ 2,00 para 981 tratados) para absorver eventuais regenerações durante a revisão humana.

## Escolha de stack (Streamlit + FastAPI vs. Marimo sugerido)

O Guia de Projeto lista Marimo como ferramenta sugerida de prototipagem, sem restringir framework na rubrica. Adotamos **Streamlit + FastAPI** compartilhando o mesmo motor congelado (`app/motor.py`, verificado por hash SHA-256) por três razões operacionais: (1) interface limpa e imediatamente navegável por usuário não técnico (filas operacionais, ficha com TreeSHAP, briefing transparente e simulador de ROI), (2) separação limpa para consumo via API REST (`POST /v1/prever`, validação Pydantic, autenticação SHA-256 em nuvem e coleção `Vitaliza.postman_collection.json` parametrizada com `D001`, `{{base_url}}` e `{{api_key}}` vazia) e (3) empacotamento direto em contêiner (`deploy/Dockerfile`) pronto para execução privada em Cloud Run + IAP.

## Reprodução na raiz do projeto

Com o ambiente Python 3.13 ativo, instale as dependências de requirements.txt. Se a Prata estiver vazia, rode primeiro a limpeza com a Bronze original disponível.

```powershell
python src/limpeza_qualidade_dados.py
python src/preparar_app.py
python -m streamlit run app/app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false --browser.serverAddress localhost
```
*(Depois, abra **http://localhost:8501** no navegador.)*

O preparo usa março e maio para treino e julho para validação. O alvo é estar sem acesso no final de 60 dias. O painel aplica XGBoost à carteira de setembro. Os arquivos privados ficam em dados/processados/ouro/app. Carregue apenas modelos gerados localmente. Os códigos são posições da carteira ordenada, válidos nesta versão.

A previsão segue as variáveis da referência. Para segmentar, restauramos a ausência da proporção ao ar livre quando não há treino, conforme ADR 027. A contagem de cada perfil deve coincidir com a tabela consolidada.

O corte inicial de 20% é ilustrativo. O piloto simula prevenção para mensais com renovação ligada. O grupo ainda precisa decidir a política e validar seu efeito. A prévia funciona offline. Em Assinante e comunicação, marque Gerar mensagens com Gemini e informe uma chave temporária ou configure GEMINI_API_KEY antes de iniciar o servidor. A ação Gerar duas variantes envia o contexto exibido ao Gemini 3.1 Flash-Lite. Não há disparo para clientes.

## Seleção atual — ADR 029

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

## Histórico anterior à ADR 029 — regressão logística

### Comparação com XGBoost em 13/12

Execute `python src/comparar_xgboost.py`. Os três modelos usam as mesmas 12 variáveis e os mesmos cortes. A logística estima efeitos aditivos no logaritmo das chances, incluindo interações explícitas como renovação desligada com vencimento próximo. O [XGBoost](https://arxiv.org/abs/1603.02754) combina árvores sequencialmente e pode descobrir interações e limiares adicionais. Testamos 200 árvores de profundidade máxima 4 e taxa de aprendizado 0,06, sem busca de hiperparâmetros.

| Modelo | AUC geral | AUC piloto | Precisão média (AP) no piloto | Brier no piloto | Perdas entre os 300 primeiros |
|---|---:|---:|---:|---:|---:|
| Logística | 0,9209 | 0,6442 | 0,1928 | 0,1016 | 81 |
| HistGradientBoosting | 0,9212 | 0,6457 | 0,1957 | 0,1022 | 80 |
| XGBoost | 0,9225 | 0,6498 | 0,1976 | 0,1024 | 76 |

O piloto inclui todos os mensalistas com renovação ligada em julho, antes do corte de score. A fila de 300 é ilustrativa. O ganho de AUC do XGBoost sobre a logística foi 0,0056, com intervalo de 95% de −0,0076 a +0,0193 em 2.000 reamostragens pareadas de assinantes. O intervalo considera os modelos fixos e uma única coorte. Julho já foi usado para comparar alternativas. Validar em outra janela antes de generalizar.

Manter a logística como referência provisória é razoável pela facilidade de explicar contribuições, pelo menor erro quadrático médio das probabilidades (Brier) e pelo resultado na fila curta. Não há evidência de superioridade definitiva. Os três superestimam a taxa média de perda (cerca de 18,6% contra 11,1%). A fila mede perdas identificadas, sem inferir quantas seriam evitadas por contato.

### Efeito do público na avaliação

O preparo mede o mesmo modelo nos ativos de 31/07 e em dois subconjuntos definidos antes do desfecho. Consulte teste.json na pasta privada do app. A ROC-AUC de 0,921 nos 14.032 ativos cai para 0,817 nos 11.685 com renovação ligada e 0,644 nos 5.509 mensais com renovação ligada. Neste último recorte ocorreram 612 perdas de acesso e a média prevista foi 18,7% contra 11,1% observado. Apresente o resultado desse público ao discutir prevenção. O corte ainda precisa de validação.

Entre 784 com renovação desligada e vencimento próximo estimado, 758 estavam sem acesso ao final. Retreinar sem os dois sinais de renovação reduz a AUC geral para 0,898. Comparar modelos na mesma população e restringir a população são testes distintos. As janelas de março, maio e julho não precisaram recorrer ao cadastro atual para preencher plano ou canal. A validação histórica não substitui o gabarito de novembro.
