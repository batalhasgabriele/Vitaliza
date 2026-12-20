# Semana 10 · Checklist final antes da submissão

**Prazo:** 20/12/2026 às 23h59 · **Branch de trabalho:** `dev` (integrar na `main` via PR revisado) · **Fonte:** case v1

## Concluído tecnicamente (20/12)

- [x] **Modelo oficial, calibração e Objetivo 5.** Hash de `modelo.joblib` (`b5a83204…`) conferido; 705 de 866 reconfirmado; calibração Platt OOF (`Brier 0,0955 < 0,0987`), regularização (`regularizacao_xgb.csv`) e experimento completo Aula 5 (`experimento_aula5_*.csv`, `AUC 0,650→0,668`, `ΔAP +0,020` IC 95% > 0, `+13` perdas nos `981` por `R$ 0,48`, ADR 037) integrados ao Notebook 18.
- [x] **Integração e exemplos Gemini.** Sinais comportamentais TreeSHAP na fila (sem constantes contratuais), retry automático somando tokens, 8/8 exemplos vigentes aprovados nos guardrails, seletor Onda 1 × Onda 2 e simulador What-If no app.
- [x] **Planilha de ROI.** `saidas/semana10/02_ROI.xlsx` regerada com sensibilidade de A (`38` empate / `79` supera B) e recalculada no Excel (`C19 = 656,46`, zero erros de fórmula).
- [x] **Deck, anexos, capturas e pacote.** `01_Conselho.html/.pdf` (6 slides, data Outubro/2026), `03_Anexos.pdf` (8 páginas, Opção A nos 12 anuais), capturas `previa_push.png`, `caso_carteira.png` e `caso_gemini.png` versionadas, `Vitaliza_Semana10.zip` e `ENTREGA/` regerados e validados (`pytest` direto com 69 testes passando).
- [x] **Guia técnico.** `docs/guia_tecnico_semana10.md` finalizado e sincronizado com o Notebook 18 (Blocos 1 a 7).

## Pendências humanas do grupo antes de submeter

- [ ] **Avaliação humana das mensagens.** Dois integrantes preencherem as colunas `humano_*` em `saidas/semana10/avaliacao_mensagens.csv` com tempo cronometrado.
- [ ] **Aprovação coletiva das premissas e ADRs.** Confirmar em grupo o teto futuro de R$ 2 mil/mês, as probabilidades dos riscos (Slide 6) e o status final das ADRs `028–036`.
- [ ] **Ensaio da banca.** Conferir se cada integrante explica qualquer número do deck ([perguntas_banca_semana10.md](perguntas_banca_semana10.md)).
- [ ] **PR `dev -> main`, Drive e Adalove.** Abrir PR revisado por colegas que não abriram o PR, subir `saidas/semana10/ENTREGA/` no Google Drive público (testar em aba anônima) e submeter individualmente na Adalove.

## Já conferido

- O saldo do Caminho A (−R$ 439) usa a margem de quem paga pelo site (R$ 34,65/mês), não a da fila inteira.
- As personas usam as contagens pós-ADR 027: `6.928`, `5.253` e `2.572`.
- Os `12` anuais vencendo em 60 dias (`score ≥ 20%`) ficam em Monitoramento na Onda 1 (Opção A), alinhados entre Slide 2, Anexo E e `app/motor.py`.
