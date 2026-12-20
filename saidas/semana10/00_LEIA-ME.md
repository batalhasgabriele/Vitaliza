# Vitaliza · Semana 10 | G09

**Recomendação ao Conselho.** Aprovar hoje só uma onda de teste de um convite de treino antes do cancelamento: R$ 1.202, com grupo de controle. A onda 1 valida operação, custo, qualidade das mensagens e ausência de dano; ela não tem poder para confirmar 2 pontos. Ampliar até R$ 2 mil por mês é uma nova deliberação, depois de cerca de seis ondas somadas, se o piso do IC de 95% ficar acima de zero, a estimativa superar 1,3 ponto, a permanência em D+90 se confirmar e não houver dano.

## Comece pela decisão

1. Abra **01_Conselho.pdf** ou baixe **01_Conselho.html**. As setas mudam de página. No slide 5, altere os meses adicionais para ver o saldo.
2. Em **02_ROI.xlsx**, abra **Piloto_Imediato**. As células C18 a C22 mostram custo, saldo, ROI, equilíbrio e prazo de retorno. Em **Caminho_A_vs_B**, linhas 20 a 29, veja quantos resgates A precisa para empatar (38) e para superar B (79). Em **Premissas**, varie B54 e B55 em uma cópia.
3. **03_Anexos.pdf** (8 páginas) reúne decisões, uso de IA, três casos da carteira, a jornada completa de D001 (perfil → score → TreeSHAP → decisão → briefing → mensagem → custo → métrica), a política de contato para os 14.753 pagantes, a operação e a qualidade das mensagens, a conta da expansão com a sensibilidade de A e a defesa do modelo.
4. Extraia **Vitaliza_Semana10.zip** para testar o aplicativo e abrir o notebook. A demonstração contém o classificador treinado e somente seis perfis fictícios.

## Mapa para a avaliação de Tecnologia

| Critério | Onde conferir (dentro do ZIP) |
|---|---|
| Modelo preditivo (40%) | `notebooks/18_semana10.ipynb` (Blocos 1–7B): escada da logística ao XGBoost (`escada_modelos_treino_teste.csv`), AUC 0,650 em julho (`diagnostico.csv`), precisão de 17,5% e recall de 53,4% no corte de 20% (`cortes.csv`), TreeSHAP global e limpo (`shap.csv`, `shap_piloto_limpo.csv`), erros por perfil (`erros_perfil.csv`), capacidade real de 981 convites (`modelos_capacidade.csv`), regularização (`regularizacao_xgb.csv`), corte por perfil (`corte_por_perfil.csv`), calibração Platt OOF (Brier 0,0955 vs. 0,0987 constante), controle de agosto (`operacao_escala.json`) e **experimento completo Objetivo 5 / Aula 5** (`experimento_aula5_*.csv`, `experimento_aula5_objetivo5.png`: extração JSON tipada em 2 rodadas com `Kappa 1,00` e ganho real no XGBoost de `AUC 0,650 → 0,668`, `ΔAP +0,020` com IC 95% > 0 e `+13` perdas nos `981` por `R$ 0,48`) |
| Integração preditivo-generativa (40%) | `app/motor.py` e `app/gemini.py`: sinais comportamentais TreeSHAP na fila (sem constantes contratuais), briefing de 7 campos sem PII nem plano (`montar_contexto`), tom por perfil (`BRIEFING_POR_PERFIL`), guardrails programáticos com 1 retry automático e soma total de tokens (`validar_mensagens`, `sinalizar`, `calcular_custo_brl`). Jornada ponta a ponta de D001 em `jornada_d001.json` e Anexo D. Pré-avaliação das 12 mensagens salvas em `avaliacao_mensagens.csv` (8/8 vigentes aprovadas na 1ª tentativa) |
| Adequação ao problema (20%) | App Streamlit em `app/app.py` para usuário não técnico, com seletor Onda 1 (20% uniforme) × Onda 2 (Indoor 15%), simulador dinâmico *What-If*, risco calibrado Platt, controle de gasto acumulado de IA na sessão e log de revisões. API opcional em `app/api.py`, testes em `tests/` (`pytest` direto via `pyproject.toml`), manual em `notebooks/17_app_local.md` e plano de operação em `notebooks/23_melhorias_nota10.md` (pontuar 14.753 pagantes leva 0,02 s) |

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
