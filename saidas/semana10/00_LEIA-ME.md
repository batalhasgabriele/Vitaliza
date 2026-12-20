# Vitaliza · Semana 10 | G09

**Recomendação ao Conselho.** Testar um convite de treino antes do cancelamento: uma onda de R$ 1.202, com grupo de controle. Ampliar, até R$ 2 mil por mês, só se o ganho de retenção em 60 dias superar 1,3 ponto sem sinais de dano.

## Comece pela decisão

1. Abra **01_Conselho.pdf** ou baixe **01_Conselho.html**. As setas mudam de página. No slide 5, altere os meses adicionais para ver o saldo.
2. Em **02_ROI.xlsx**, abra **Piloto_Imediato**. As células C18 a C22 mostram custo, saldo, ROI, equilíbrio e prazo de retorno. Em **Premissas**, varie B54 e B55 em uma cópia.
3. **03_Anexos.pdf** reúne decisões, uso de IA, três casos, capturas do app e critérios para ampliar ou parar.
4. Extraia **Vitaliza_Semana10.zip** para testar o aplicativo e abrir o notebook. A demonstração contém o classificador treinado e somente seis perfis fictícios.

## Mapa para a avaliação de Tecnologia

| Critério | Onde conferir (dentro do ZIP) |
|---|---|
| Modelo preditivo (40%) | `notebooks/18_semana10.ipynb`: escada da logística ao XGBoost (`escada_modelos_treino_teste.csv`), AUC 0,650 em julho (`diagnostico.csv`), precisão de 17,5% e recall de 53,4% no corte de 20% (`cortes.csv`), SHAP (`shap.csv`), erros por perfil (`erros_perfil.csv`) e custo e ganho da extração por IA frente à rotulagem manual (`validacao_extracao_ia.csv`, `ic_a2_vs_a0.csv`) |
| Integração preditivo-generativa (40%) | `app/gemini.py`: o briefing junta perfil, score e sinais do cliente (`montar_contexto`), o tom muda por perfil (`BRIEFING_POR_PERFIL`), regras barram promessas (`validar_mensagens`) e o custo de tokens é calculado (`calcular_custo_brl`) |
| Adequação ao problema (20%) | App Streamlit em `app/app.py` para quem não é técnico, API opcional em `app/api.py`, testes em `tests/` e manual em `notebooks/17_app_local.md` |

## Demonstração em três movimentos

- **D001** na fila Prevenção. Confira os sinais de risco e as duas opções salvas do Gemini. Uma mensagem pode passar para revisão. O sistema não dispara campanhas.
- **D005** em Recuperação. O score de 99,7% acompanha uma renovação já desligada. O app bloqueia o convite preventivo.
- Em **Retorno financeiro do piloto**, compare um e três meses extras. O saldo passa de perda de R$ 583 para ganho de R$ 656 com dois pontos adicionais de retenção. É um cenário de teste.

## Executar após extrair o ZIP

Ambiente de referência com Python 3.13. No Windows, abra o PowerShell na pasta que contém os arquivos extraídos. A instalação inicial requer acesso à internet.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-app.txt
.\Iniciar Vitaliza.cmd
```

Em macOS ou Linux, use `python3.13 -m venv .venv`, `.venv/bin/python -m pip install -r requirements-app.txt` e `.venv/bin/python -m streamlit run app/app.py --server.address 127.0.0.1`.

Acesse [o app local](http://127.0.0.1:8501). Para testar o Gemini com os seis perfis fictícios, abra também `Iniciar Demonstracao.cmd`, na porta 8503, e siga `04_Validar_Gemini.md`. Os exemplos salvos indicam a origem do texto. Para uma chamada nova, use uma chave própria no campo da sessão e escolha **Gerar duas mensagens com Gemini** em Prevenção. O briefing do perfil sintético vai para a API do Google e pode consumir cota. Nunca compartilhe a chave ou o arquivo .env.

**API opcional.** Em outro terminal, abra `Iniciar API.cmd` e importe `Vitaliza.postman_collection.json` no Postman. Use [a documentação local](http://127.0.0.1:8000/docs). Com a configuração padrão local, a API de previsão funciona sem credenciais e sem Gemini. Mantenha o serviço em 127.0.0.1.

**Conferência técnica.** Instale as bibliotecas de `requirements.txt` para executar `notebooks/18_semana10.ipynb` do início ao fim sobre os agregados. Os gráficos e resultados já estão salvos. Os scripts de treinamento e preparação exigem a base autorizada. O modelo é o mesmo da carteira de setembro. Consulte `notebooks/17_app_local.md` para detalhes e `SHA256SUMS.txt` para integridade dos arquivos. Carregue somente arquivos joblib de origem confiável.
