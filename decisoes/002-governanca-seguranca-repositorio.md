# ADR 002: Governança e Segurança do Repositório

- **Data:** 22/10/2026
- **Autor(a) / Responsável:** Gabriele Batalha / Equipe Vitaliza
- **Branch / Worktree:** `dev`
- **Status:** Aprovada / Implementada

---

## 1. Contexto e Motivação
O repositório Git do projeto será compartilhado entre 5 integrantes da equipe, agentes de IA e repositório remoto. Faz-se necessário evitar vazamento de credenciais de ambientes e prevenir o commit de arquivos de dados pesados que excederiam o limite do GitHub e degradariam a performance do Git.

## 2. Decisão Adotada
1. As pastas de dados no nível de indivíduo — tanto originais (`dados/brutos/`) quanto derivadas (`dados/processados/`, camadas Prata e Ouro) — permanecem no `.gitignore` (atualizado em `12/12/2026` após feedback da Semana 5 para conformidade estrita com a regra `GOV-004`, privacidade/LGPD e eliminação de cópias duplicadas em repositório público). Cada integrante reproduz localmente Prata e Ouro a partir da Bronze via pipeline em `src/`.
2. Arquivos de ambiente e segredos (`.env`, chaves de API) foram adicionados ao `.gitignore`.
3. O repositório versiona apenas: códigos-fonte (`src/`), testes (`tests/`), notebooks metodológicos (`notebooks/`), documentação (`docs/`), relatórios e tabelas agregadas (`saidas/`) e logs de decisão (`decisoes/`).

## 3. Consequências e Impacto no Case
- Elimina a exposição de dados pessoais (`email`, `data_nascimento`, `cidade`, textos livres) em repositório público e alinha a governança do Git à regra `GOV-004` e ao `README.md`.
- Reduz o peso do repositório (~147 MB de bases processadas/duplicadas removidas do rastreamento) e evita divergências entre cópias soltas e camadas Prata/Ouro.
- Garante reprodutibilidade ponta a ponta: qualquer integrante gera `dados/processados/prata/` e `dados/processados/ouro/` localmente executando o pipeline sobre `dados/brutos/`.
