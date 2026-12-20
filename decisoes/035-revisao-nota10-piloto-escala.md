# ADR 035: Revisão rumo à nota 10 · piloto separado da escala e afirmações corrigidas

- **Data:** 20/12/2026
- **Autor(a) / Responsável:** Claude Code a pedido de Igor Oliveira (proposta; aprovação do grupo pendente em `docs/revisao_cruzada_semana10.md`)
- **Branch / Worktree:** dev
- **Status:** Implementada localmente · aguarda aprovação do grupo

---

## 1. Contexto e Motivação
Uma avaliação simulada da entrega (nota estimada 8,7) apontou quatro afirmações frágeis no deck revisado de 19/12, divergência entre o deck (autorização antecipada de escala) e os anexos (nova deliberação), falta de uma jornada completa de um mesmo caso, de uma política de contato para toda a carteira, de sensibilidade do caminho A, de um desenho experimental compatível com o efeito esperado e atribuição incorreta de ganhos de regras à IA generativa no guia técnico.

## 2. Decisão Adotada
- **Pedido ao Conselho:** aprovar hoje só a onda 1 de B (R$ 1.202). A escala até R$ 2 mil/mês é nova deliberação, após cerca de seis ondas somadas (5.886 por braço, efeito detectável de 1,96 ponto), se o piso do IC de 95% ficar acima de zero, a estimativa superar 1,294 ponto, a permanência em D+90 se confirmar e não houver dano. Exigir piso acima do equilíbrio pediria cerca de 45 mil por braço, inviável.
- **Afirmações corrigidas:** "A, só com 100% de acerto" → A empata com 38 resgates e supera B a partir de 79 (50% adicionais); "77 vezes mais" → valor esperado por convite (R$ 1,23 de custo, R$ 1,89 de margem esperada com 2 pontos); "saída de 8,6% para 28,3%" → indicador composto (saída ou renovação desligada), com perda de acesso de 1,23% para 3,54% separada; escala condicionada a critérios explícitos.
- **Corte por perfil:** Indoor em 15% vira a onda 2 proposta (recall geral 53,4% → 64,1%; fila 2.624; 33 s por revisão).
- **Modelo:** XGBoost mantido pela captura na capacidade real (208 perdas nos 981 contra 194 da logística); logística como desafiante. Score tratado como ordenação; conta financeira usa taxa observada.
- **IA generativa:** nova regra `conteudo_nao_confirmado` bloqueia novidades de catálogo; o app registra a decisão e o tempo do revisor. Ganhos de A2, `post` e `suporte` são de regras e dados estruturados, não do Gemini.

## 3. Consequências e Impacto no Case
Deck (`src/conselho_v1.html`), anexos (8 seções), planilha (sensibilidade de A em `Caminho_A_vs_B`), LEIA-ME, guia técnico e notas do deck alinhados. Novas saídas reprodutíveis por `src/analises_nota10.py` e `src/avaliar_mensagens.py`. Nenhuma premissa financeira, modelo ou dado bruto foi alterado; os números centrais (R$ 1.202, +R$ 656, 1,294 ponto, 1.963 elegíveis) permanecem. Pendências humanas: revisão cruzada, avaliação de 50 mensagens, ensaio coletivo e aprovação das premissas. Controle em `docs/plano_melhorias_nota10.md`.
