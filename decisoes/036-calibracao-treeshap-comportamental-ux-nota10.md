# ADR 036: Sinais comportamentais TreeSHAP, calibração Platt OOF, retry no Gemini e UX corporativa

- **Data:** 20/12/2026
- **Autor(a) / Responsável:** Gabriele Batalha / Equipe de Tecnologia (com revisão técnica assistida por IA; aguarda validação final coletiva no PR `dev -> main`)
- **Branch / Worktree:** `dev`
- **Status:** Implementada localmente · aguarda aprovação final do grupo no PR `dev -> main`

---

## 1. Contexto e Motivação
Uma auditoria técnica detalhada frente à rubrica da Semana 10, às aulas 5–8, ao feedback da Semana 5 e ao deck de Negócios apontou melhorias de alto impacto que podiam ser implementadas sem alterar a ordenação do modelo congelado nem os números acordados com Negócios (`1.963` elegíveis, `981` tratados, `R$ 1.202`, `+R$ 656,46`, `1,294 p.p.`):

1. Em `app/motor.py`, a explicação TreeSHAP global fazia com que 2 dos 3 sinais exibidos e enviados ao Gemini para toda a fila de Prevenção fossem constantes contratuais (`Plano mensal` e `Renovação desligada e vencimento próximo`), desperdiçando personalização e confundindo o usuário de CRM.
2. O score bruto do `modelo.joblib` tinha `Brier = 0,1024` (acima da previsão constante `0,0987`) por superestimar a taxa de julho (`18,65%` vs. `11,11%`), e não havia registro comparativo de regularização do XGBoost.
3. Em `exemplos_gemini.json`, 25% das mensagens salvas (3/12) ainda violavam a regra `conteudo_nao_confirmado`, e `app/gemini.py` não fazia re-tentativa automática ao barrar uma resposta.
4. No app e na coerência entre documentos: faltavam seletor da Onda 2 (`Indoor em 15%`), simulador dinâmico *What-If*, contador acumulado de custo de IA e alinhamento dos 12 anuais vencendo em 60d entre Slide 2, Anexo E e `app/motor.py`; além disso, `pytest` puro falhava por ausência de `pyproject.toml`, e `caso_carteira.png`/`caso_gemini.png` não estavam rastreados no Git.

## 2. Decisão Adotada
- **TreeSHAP comportamental na fila (`app/motor.py`):** para assinantes mensais com renovação ligada, filtrar as 4 constantes contratuais (`mensal`, `anual_vence_60d`, `renovacao_desligada`, `desligada_e_vence_60d`) ao selecionar os top 3 sinais explicativos; manter o TreeSHAP global para anuais e renovações desligadas.
- **Briefing limpo e retry com contabilidade total (`app/gemini.py`):** remover `"plano"` do payload JSON enviado ao Gemini, reforçar a instrução contra presunção de modalidade específica, implementar 1 re-tentativa automática somando tokens e custos de todas as tentativas e regenerar `exemplos_gemini.json` (8/8 mensagens vigentes aprovadas na 1ª tentativa).
- **Calibração Platt monotônica fora do treino (`src/analises_nota10.py`, `app/motor.py`, `app/app.py`):** ajustar Platt sobre os log-odds do modelo congelado em julho (fora do treino mar+mai), validando em 5 folds OOF (`Brier = 0,0955 < 0,0987` constante; média `11,11%`; ordenação 100% preservada). Registrar grade de regularização em `regularizacao_xgb.csv` (`depth=3, mcw=20, L2=5` reduzindo gap treino–teste de `+5,9 p.p.` para `+1,0 p.p.`) como desafiante para 29/11.
- **UX corporativa (`app/app.py`) e justificativa de ferramenta (`ADR 028`):** incluir seletor de política (`Onda 1 · Uniforme` vs. `Onda 2 · Indoor 15%`), simulador dinâmico *What-If*, custo acumulado de IA na sessão vs. teto de `R$ 40.000/mês`, log acumulado de revisões e justificativa formal de Streamlit frente ao Marimo na ADR 028.
- **Coerência Negócios × Tech (Opção A nos 12 anuais):** manter os 12 anuais vencendo em 60d (`score ≥ 20%`) em **Monitoramento na Onda 1** (alinhando Slide 2, Anexo E, `politica_contato.csv` e `app/motor.py`), registrando o teste de CS (`R$ 216`) como hipótese futura fora do piloto. Ajustar data do Slide 1 para `Outubro de 2026` e tempo de pontuação para `0,02 s`.
- **Reprodutibilidade:** adicionar `pyproject.toml` (`pythonpath = ["."]`), versionar as capturas necessárias no `.gitignore`, atualizar Bloco 7 do `notebooks/18_semana10.ipynb` e regerar `02_ROI.xlsx` (recalculado no Excel), PDFs, ZIP e pasta `ENTREGA/`.
- **Objetivo 5 (rodada ampliada de extração JSON tipada):** mantido para deliberação imediata após o fechamento desta entrega técnica.

## 3. Consequências e Impacto
- `modelo.joblib` (SHA-256 `b5a83204...`) e todos os números centrais do negócio (`1.963`, `981`, `R$ 1.202`, `+R$ 656,46`, `1,294 p.p.`, `705/866`) permanecem intactos e 100% reconciliados.
- `pytest` direto passa integralmente (`69` testes) e o pacote de entrega é reproduzível sem dependências ausentes no Git.
- Restam exclusivamente as ações humanas do grupo antes do envio: preenchimento das colunas `humano_*` de `avaliacao_mensagens.csv` por dois integrantes, aprovação das ADRs e revisão do PR `dev -> main`.
