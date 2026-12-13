# ADR 026: Preservação do Histórico Antigo do Git (Sem `git filter-repo`)

- **Data:** 12/12/2026
- **Autor(a) / Responsável:** Gabriele Batalha / Equipe
- **Branch / Worktree:** `dev`
- **Status:** Aprovada / Implementada

---

## 1. Contexto e Motivação
Após a remoção de `dados/processados/` do rastreamento atual do Git e sua inclusão no `.gitignore` (revisão da [ADR 002](002-governanca-seguranca-repositorio.md) em conformidade com o feedback da Semana 5 e a regra `GOV-004`), ficou pendente a decisão coletiva sobre reescrever ou não o histórico antigo do repositório com `git filter-repo` para expurgar commits anteriores que haviam versionado bases processadas.

## 2. Decisão Adotada
1. **NÃO apagar nem reescrever o histórico antigo do Git** — ou seja, **não executar `git filter-repo`** (nem `BFG` ou `git filter-branch`) e não realizar `force-push` destrutivo nas branches compartilhadas (`dev` e `main`).
2. Manter a conformidade de governança garantida a partir do estado atual do repositório (`dados/brutos/` e `dados/processados/` bloqueados no `.gitignore`, conforme [ADR 002](002-governanca-seguranca-repositorio.md)), sem versionar novos arquivos de dados em nível de indivíduo.

## 3. Consequências e Impacto no Case
- **Segurança operacional para a equipe:** evita quebra de branches locais, worktrees e PRs dos 5 integrantes, bem como perda de referências de hashes de commits citados em ADRs e relatórios.
- **Rastreabilidade mantida:** preserva integralmente a trilha de auditoria e autoria das entregas ao longo do módulo.
- **Trade-off aceito:** os blobs antigos permanecem no histórico anterior do Git; o risco de privacidade é mitigado pelo fato de o dataset do case Vitaliza ser integralmente fictício/sintético para fins de aprendizagem, enquanto a estrutura ativa do repositório segue estritamente limpa.
