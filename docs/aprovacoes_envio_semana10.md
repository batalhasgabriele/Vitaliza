# Semana 10 · Pendências críticas antes do envio

**Prazo:** 20/12/2026 às 23h59 · **Branch:** `negocios/slides-2-3-4-lorena` · **Fonte:** case v1

O deck `src/conselho_v1.html` foi revisado com apoio de IA (Claude), com aprovação de Lorena Ferreira. Os detalhes de cada slide e as fontes dos números estão em `docs/notas_deck_conselho.md`.

## Antes de enviar

- [x] **Modelo oficial.** (20/12: hash local = `exemplos_gemini.json`; 705 de 866 reconfirmado.) O `modelo.joblib` desta máquina não tem o hash registrado em `saidas/semana10/exemplos_gemini.json`. Definir a cópia oficial e confirmar com ela o "705 de 866" do slide 4.
- [x] **Planilha de ROI.** (20/12: regerada com sensibilidade de A e recalculada no Excel; C19 = 656,46.) Gerar `saidas/semana10/02_ROI.xlsx`. O deck a cita como fonte nos slides 3 e 5.
- [x] **Captura do app.** (o renderizador substitui `{{PUSH}}` por `previa_push.png`.) Substituir `{{PUSH}}` no deck pela captura do app.
- [x] **PDF do Conselho.** (20/12, seis slides, margens conferidas.) Gerar de novo a partir do HTML final e conferir os seis slides.
- [x] **Anexos.** (20/12: 8 seções; diário e uso de IA atualizados. Notas do deck seguem em `docs/notas_deck_conselho.md`.) Levar `docs/notas_deck_conselho.md` para o anexo. Completar o diário de decisões (Anexo A) e o registro de uso de IA (Anexo B), incluindo esta revisão do deck.
- [ ] **Premissas do grupo.** Confirmar o teto de R$ 2 mil por mês (agora deliberação futura, não pedido de hoje) e as probabilidades dos riscos (slide 6). Registrar em `docs/revisao_cruzada_semana10.md`.
- [ ] **Guia técnico.** Revisão de `docs/guia_tecnico_semana10.md` por alguém da trilha de Tecnologia.
- [ ] **Ensaio.** Cada integrante consegue explicar qualquer número do deck. Roteiro: `docs/perguntas_banca_semana10.md`.
- [ ] **PR e envio.** Integrar a branch na `dev`, avisar o grupo e combinar quem envia e a que horas.

## Já conferido

- O saldo do Caminho A (−R$ 439) está correto: A usa a margem de quem paga pelo site (R$ 34,65/mês), não a da fila inteira.
- As personas usam as mesmas contagens do app: 6.928, 5.253 e 2.572. Contagens anteriores só aparecem como "antes".
