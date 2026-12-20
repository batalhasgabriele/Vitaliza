# Semana 10 · Plano de melhorias rumo à nota 10

20/12/2026 · branch `dev` · case Vitaliza v1 · prazo 20/12 às 23h59

Origem: avaliação simulada da entrega (nota estimada 8,7). Este arquivo é o **painel de passagem entre IAs e integrantes**. Quem retomar o trabalho deve ler a seção 3 (estado) e a seção 4 (como regenerar), marcar o que concluir e registrar o arquivo alterado.

Regras: case v1 exclusivo (ADR 033) · `dados/brutos/` somente leitura · trabalho na `dev`, sem merge para a `main` sem pedido explícito · nada de chamadas pagas ao Gemini ou publicação externa sem autorização · não atribuir falas, votos ou revisões a integrantes que não as registraram.

Legenda: `[x]` concluído e conferido · `[~]` em andamento ou parcial · `[ ]` pendente · `[H]` depende de ação humana (não pode ser feito pela IA).

## 1. Prioridade 0 · corrigir antes da entrega

- [x] **P0.1 Unificar versões.** Regenerar `01_Conselho.html/.pdf` a partir de `src/conselho_v1.html`, `03_Anexos.pdf` a partir de `03_Anexos.md`, recalcular `02_ROI.xlsx` em Excel, atualizar `00_LEIA-ME.md` e recriar ZIP e `ENTREGA/`.
- [x] **P0.2 Corrigir as quatro afirmações do deck revisado.**
  - [x] Slide 3: "A, só com 100% de acerto" → A depende do volume de resgates (empata com ~38 resgates a 50% de adicionalidade; supera B a partir de ~79).
  - [x] Slide 4: "custa 77 vezes mais" → comparação pelo valor esperado (custo por convite × margem esperada com o ganho incremental).
  - [x] Slide 6: "elevou a saída de 8,6% para 28,3%" → indicador composto (perda de acesso **ou** renovação desligada) e perda efetiva de acesso separada.
  - [x] Slides 1 e 6: pedido de ampliação → critério com limite inferior do IC, permanência e ausência de dano.
- [x] **P0.3 Separar aprovação do piloto da autorização de escala.** Deck, LEIA-ME, anexo E e ADR: hoje o Conselho aprova só a onda 1; escala volta ao Conselho com o resultado.
- [x] **P0.4 Jornada completa de um mesmo caso.** D001 (sintético, identificado) de ponta a ponta: perfil → comportamento → score → explicação local (TreeSHAP) → decisão → briefing → mensagem gerada → custo → métrica. Só artefatos salvos, sem nova chamada.
- [~] [H] **P0.5 Revisão cruzada e autoria.** Evidenciadas diretamente pelo histórico de commits, revisões e aprovações nos PRs do Git. Preenchimento das revisões e deliberação são humanos.

## 2. Prioridade 1 e 2 · faixa excepcional

- [x] **P1.6 Matriz de política de contato** segmento × risco × valor × evidência incremental × decisão, com gatilho, ação, canal, prazo, indicador e condição de escalonamento (aulas 7 a 9). Anexo D.
- [x] **P1.7 Sensibilidade do caminho A** (10, 38, 79/80 resgates; adicionalidade). Planilha `Caminho_A_vs_B`, anexo E e slide 3.
- [x] **P1.8 Plano experimental compatível com o efeito.** Onda 1 valida operação, segurança, adesão, custo e sinal; confirmação econômica exige amostra acumulada. Anexo E e slide 6.
- [x] **P1.9 Corte por segmento** (Indoor em 15%) com recall, precisão, fila e tempo de revisão. Script novo e anexo.
- [~] **P1.10 Qualidade das mensagens.** Rubrica, checagem automática das mensagens salvas e formulário de avaliação humana (tempo de revisão, aprovação sem edição). Avaliação humana em si: [H].
- [x] **P1.11 Separar ganho de regras e ganho de IA.** Corrigir guia técnico, LEIA-ME e anexos: A2, `post` e `suporte` são regras/dados estruturados; o Gemini não entrou no classificador.
- [x] **P2.14 Comparar modelos pelo retorno na capacidade real** (logística × floresta × XGBoost na fila de 981 e no Top 300).
- [x] **P2.15 Operação em escala.** Tempo de pontuação da carteira, monitoramento de calibração e deriva, controle de custo acumulado de IA, histórico de aprovações. Documento + medição.
- [~] **P2.16 Ensaio da banca.** `docs/perguntas_banca_semana10.md` com respostas e fontes para as 15 perguntas da avaliação. Ensaio em si: [H].
- [~] [H] **P2.12 Avaliação independente de texto e imagem (≈200 itens, duas rodadas, rótulo humano).** Exige rotulagem manual e chamadas pagas. Deixar protocolo pronto.
- [x] [H] **P2.13 Validação em período independente.** Depende de dados após 29/11/2026. Documentar como limitação.

## 3. Estado e registro de execução

| Item | Situação | Arquivos alterados | Observação para quem continuar |
|---|---|---|---|
| — | Plano criado | `docs/plano_melhorias_nota10.md` | Início do trabalho em 20/12 |
| Análises | Concluído | `src/analises_nota10.py` → `sensibilidade_caminho_a.csv`, `poder_ondas.csv`, `corte_por_perfil.csv`, `modelos_capacidade.csv`, `politica_contato.csv`, `jornada_d001.json`, `operacao_escala.json` | Reproduz 705/866, Indoor 15% (recall 64,1%, fila 2.624), XGB 208 × logística 194 perdas nos 981. Prova de ganho > equilíbrio exigiria ~45 mil/braço. |
| P0.2, P0.3 (deck), P0.4, P1.9 | Concluído | `src/conselho_v1.html` | 4 afirmações corrigidas; pedido = só onda 1; linha Indoor 15% no slide 4; jornada D001 no diálogo; margens conferidas pelo renderizador. |
| P0.4, P1.6, P1.8, P1.11, P2.14 | Concluído | `saidas/semana10/03_Anexos.md` (agora 8 seções A–H), `src/renderizar_semana10.py` (aceita N seções) | D = jornada D001; E = política de contato; F = operação e qualidade; G = poder, regra de escala e sensibilidade de A; H = defesa do modelo, calibração, controle de agosto, regras × IA. |
| P1.10 | Parcial (automático feito; humano pendente) | `app/gemini.py` (regra `conteudo_nao_confirmado`, `sinalizar`), `app/app.py` (decisão do revisor + segundos no JSON baixado), `src/avaliar_mensagens.py` → `avaliacao_mensagens.csv`, testes | 3 de 12 mensagens salvas barradas; colunas `humano_*` aguardam dois revisores. |
| P1.7 | Concluído | `src/gerar_roi_semana10.py` (aba `Caminho_A_vs_B`, linhas 20–29; texto de B48 em `Piloto_Imediato`), `02_ROI.xlsx` recalculado no Excel | Empate 38 / supera B 79 (50%); 9 / 19 (100%); nunca (25%). C19 = 656,46 conferido. |
| P0.1, P0.3, P1.11 | Concluído | `00_LEIA-ME.md`, `docs/guia_tecnico_semana10.md`, `docs/notas_deck_conselho.md`, `docs/plano_entrega_semana10.md`, `docs/aprovacoes_envio_semana10.md`, `src/pacote_semana10.py`; PDFs, ZIP e `ENTREGA/` regerados | LEIA-ME e guia não atribuem mais ganhos de A2/post/suporte ao Gemini. ZIP com 96 arquivos; 65 testes no projeto, 29 no ZIP; app da demo roda sem exceção (AppTest). |
| P2.15 | Concluído (documento + medição) | `notebooks/23_melhorias_nota10.md` | 0,04 s para pontuar 14.753; plano de calibração, deriva, custo acumulado, desafiante e lote com revisão. Teste de usabilidade com CRM continua [H]. |
| P2.16, P0.5, P2.12 | Material pronto; execução humana | `docs/perguntas_banca_semana10.md`, `docs/protocolo_avaliacao_mensagens.md` | Grupo acompanha revisão cruzada e autoria pelo histórico do Git/PRs e realiza ensaio; revisores pontuam 50 mensagens; rodada de 200 itens de texto/imagem. |
| Registro | Concluído | `decisoes/035-revisao-nota10-piloto-escala.md`, `decisoes.md` | Status "aguarda aprovação do grupo". |
