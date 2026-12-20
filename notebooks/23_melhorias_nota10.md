# 23 · Melhorias rumo à nota 10 · análises, operação e reprodução

20/12/2026 · case v1 · dev · Claude Code a pedido de Igor · [ADR 035](../decisoes/035-revisao-nota10-piloto-escala.md) · painel em [plano de melhorias](../docs/plano_melhorias_nota10.md)

## 1. Como reproduzir

```powershell
.\.venv\Scripts\python.exe src\analises_nota10.py      # camada Prata + modelo do app; ~2 min
.\.venv\Scripts\python.exe src\avaliar_mensagens.py    # só arquivos salvos; sem chamada ao Gemini
.\.venv\Scripts\python.exe src\gerar_roi_semana10.py   # depois abrir e salvar em Excel
.\.venv\Scripts\python.exe src\renderizar_semana10.py  # deck (6) e anexos (8)
.\.venv\Scripts\python.exe src\pacote_semana10.py      # ZIP e pasta ENTREGA
```

O script de análises não treina o modelo do app nem altera premissas. Ele reconstrói julho como em `auditar_piloto.py` (cortes de março e maio para treino, julho para teste, mensais com renovação ligada) e a carteira de setembro como em `validacao_final.py`.

## 2. Resultados

| Pergunta | Resultado | Arquivo |
|---|---|---|
| 705 de 866 com score ≥ 40% já desligaram a renovação? | Sim, reproduzido | log do script |
| Sensibilidade de A (margem web R$ 34,645, cupom R$ 35,91, operação R$ 600, 3 meses) | 50% adicionais: empate com 38 resgates, supera B (+R$ 656,46) com 79. 100%: 9 e 19. 25%: nunca | `sensibilidade_caminho_a.csv` |
| Poder por ondas (p = 17,54%, α = 5%, poder 80%) | 1 onda: 4,81 p.p.; 3: 2,78; 6: 1,96. 2 p.p. contra zero: 5.670/braço; contra o equilíbrio de 1,294: ~45.400/braço | `poder_ondas.csv` |
| Indoor em 15% | Recall 53,4% → 64,1% (indoor 30,9% → 60,5%); precisão 17,5% → 15,6%; fila 1.963 → 2.624; revisão 44 s → 33 s | `corte_por_perfil.csv` |
| Modelos na capacidade real | Perdas nos 981: XGBoost 208, Random Forest 205, HistGB 200, logística 194. Top 300: logística 81, XGBoost 76 | `modelos_capacidade.csv` |
| Política de contato | 6 públicos, 14.753 pessoas, R$ 405,5 mil/mês | `politica_contato.csv` |
| Jornada D001 | Score 36,9% (calibrado 22,5%); sinais comportamentais TreeSHAP: dias sem treinar +0,78, treinos/mês −0,30, queda de uso +0,12 | `jornada_d001.json` |
| Calibração em julho | Bruto: 18,65% × 11,11% (Brier 0,1024 vs. 0,0987 constante). Platt OOF 5-fold: média 11,11%, **Brier 0,0955** (vence constante; ordenação preservada) | `operacao_escala.json` |
| Regularização XGBoost | `d=3, mcw=20, L2=5` reduz gap treino–teste de +5,9 p.p. para +1,0 p.p. (AUC 0,653; Top-300: 82; Top-981: 205) | `regularizacao_xgb.csv` |
| Experimento Objetivo 5 / Aula 5 | Schema JSON tipado (`tema`, `cita_prova`, `tem_prazo`) em `onboarding`: `Kappa 1,00` (`n=200`, 2 rodadas); `AUC 0,650→0,668`, `ΔAP +0,020` (IC 95% `[+0,0086; +0,0329]`), `+13` perdas nos `981` por `R$ 0,48` deduplicado | `experimento_aula5_*.csv` |
| Julho só no controle de agosto | AUC 0,636, precisão 19,6%, recall 47,8% (n = 1.371) | `operacao_escala.json` |
| Mensagens salvas | 12 mensagens: 8/8 vigentes em `exemplos_gemini.json` aprovadas na 1ª tentativa; 1 histórica (17/12) barrada por catálogo | `avaliacao_mensagens.csv` |

Limites: o efeito proporcional ao risco usado no saldo por modelo (11,4% relativo, equivalente a 2 pontos na fila de 20%) é hipótese; julho foi reutilizado na seleção; o recorte do controle depende de quem continuou na campanha.

## 3. Como o protótipo evolui para operação

| Tema | Hoje no protótipo | Na operação |
|---|---|---|
| Desempenho | Pontuar 14.753 pagantes leva 0,02 s (média de 10 execuções, `operacao_escala.json`) | Lote diário; o gargalo é a revisão humana, não o modelo |
| Lote com revisão | Fila de prevenção (Onda 1 uniforme 20% e Onda 2 Indoor 15%), duas opções por pessoa, simulador What-If e log acumulado de revisões na sessão | Gerar em lote só para os sorteados, gravar decisões numa tabela de auditoria, enviar pelo CRM após aprovação |
| Custo de IA | Custo real somando todas as tentativas (incl. retry de guardrail) e gasto acumulado da sessão vs. R$ 40 mil; reserva de R$ 0,002035 por tratado | Somar o custo de todas as tentativas, inclusive rejeitadas, contra o teto de R$ 40 mil; alerta a 80% da reserva da onda |
| Calibração e deriva | Calibração Platt OOF implementada no app (Brier 0,0955 < 0,0987 constante; corte 20% ≡ 11,7% calibrado) | Semanal: score calibrado × taxa observada por faixa, Brier, AUC no público acionável e PSI dos 12 atributos. Recalibrar com a janela mais recente; retreinar se a AUC cair abaixo de 0,60 |
| Modelo desafiante | Logística e XGBoost regularizado (`d=3, mcw=20, L2=5`) + `A1` (`NaN` nativo) avaliados lado a lado | Manter em sombra; promover se superar o modelo atual na fila real após o gabarito de 29/11 |
| Segurança | Seis perfis fictícios no ZIP, chave fora dos arquivos, API em 127.0.0.1 | Autorização de tratamento antes de enviar briefings reais ao provedor; logs sem identificador |
| Usabilidade | Interface de uma tela; sem teste com usuário de CRM registrado | Teste com uma pessoa de CRM: tarefa "decidir três casos", tempo e dúvidas anotados |
