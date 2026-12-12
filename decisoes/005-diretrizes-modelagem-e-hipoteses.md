# ADR 005: Diretrizes Metodológicas de Modelagem Preditiva e Formulação de Hipóteses

- **Data:** 25/10/2026 *(Revisada em 12/12/2026 após feedback da Semana 5)*
- **Autor(a) / Responsável:** Gabriele Batalha / Equipe Vitaliza
- **Branch / Worktree:** `dev`
- **Status:** Aprovada / Implementada

---

## 1. Contexto e Motivação
A retenção preditiva orientada a negócios exige um alinhamento estrito com os materiais didáticos do Módulo 2 do MBA Inteli, evitando armadilhas clássicas como vazamento temporal (*data leakage*), inferência causal ingênua e infração de princípios éticos da LGPD.

## 2. Decisão Adotada
Consolidar as diretrizes metodológicas obrigatórias para o time de modelagem (referência detalhada em `docs/aprendizados_aulas.md`):
1. **Estrutura Obrigatória de Hipóteses em 3 Partes:**
   - *Afirmação Causal:* Relação de causa e efeito clara ("X faz Y acontecer").
   - *Métrica Objetiva:* Medida específica extraída dos dados ("Medido por...").
   - *Critério de Refutação Pré-estabelecido:* Corte que invalida a hipótese se não comprovado ("Cai se...").
   - Organização estrita nos 4 galhos da Árvore MECE (Entrada, Uso, Contrato e Social).
2. **A Tríade do Case:**
   - *Prever:* Risco individual de saída até 29/11/2026 (probabilidade contínua de 0.0 a 1.0).
   - *Decidir:* Prescrição de intervenção priorizando quem só fica se for contatado, poupando os "cães adormecidos".
   - *Valorar:* Avaliação do retorno financeiro líquido respeitando limites de capacidade operacional (1.500 contatos/mês).
3. **Blindagem contra Vazamento Temporal (*Data Leakage*):**
   - Nenhuma variável pode incorporar informações geradas após a data de corte oficial (`30/09/2026`).
   - Proibido usar métricas induzidas pelo próprio cancelamento (ex: frequência zero no mês de cancelamento).
4. **Governança Ética e Conformidade com a LGPD:**
   - Na base da Vitaliza, `idade` não apresentou poder discriminatório univariado relevante (`AUC = 0,5088`, conforme [ADR 006](006-eda-e-portfolio-hipoteses-mece.md)), mas é **mantida para análise descritiva** (perfil da carteira e dos segmentos) e para verificação exploratória de padrões por faixa etária.
   - Em conformidade com o Princípio da Não Discriminação (Art. 6º, IX da LGPD), variáveis demográficas sensíveis (`idade` e `sexo`) **não podem** ser usadas em regras automatizadas de diferenciação de preço ou exclusão de benefícios/ofertas.
   - Variáveis demográficas sem sinal preditivo univariado (como `sexo`, com AUC próximo de 0,50) não entram como preditoras principais no modelo de churn, servindo a análises descritivas e auditoria de equidade.

## 3. Consequências e Impacto no Case
- Garante que os modelos preditivos sejam defensáveis perante o conselho executivo e auditáveis segundo as normas regulatórias brasileiras.
