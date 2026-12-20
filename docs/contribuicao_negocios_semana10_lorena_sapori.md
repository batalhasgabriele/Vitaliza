# Contribuição de Negócios · Semana 10 · propostas para os slides 2, 3 e 4

**Autora:** Lorena Sapori (trilha de Negócios), com apoio de IA (Claude) · **Data:** 19/12/2026 · **Status:** proposta para revisão do grupo no PR

Propostas que saíram da minha revisão do deck do Conselho (`src/conselho_v1.html`) contra a rubrica da Semana 10 e as três deliberações do professor de Negócios. Não alterei os slides: o grupo decide no PR o que incorporar. Todos os números vêm de arquivos do repositório (fontes no fim).

## 1. Slide 2 · Decisão por perfil (deliberação 2: intervir, monitorar ou deixar ir)

O slide mostra quem é elegível, mas não diz a decisão para o resto da carteira. Proposta de leitura completa dos 14.753 pagantes:

| Decisão | Quem | Clientes | Por quê |
|---|---|---:|---|
| **Intervir agora** (teste do Caminho B) | Mensais com renovação ligada e score ≥ 20% | 1.963 (1.454 Atleta ao Ar Livre, 434 Praticante Indoor Regular, 75 Hábito Fraco) | Risco alto, público identificável hoje, ação barata e com grupo de controle |
| **Deixar ir** (sem campanha) | Quem já desligou a renovação | 2.255 | Nenhuma ação da campanha de agosto mudou o desfecho: 94,8% fora no controle e 94,4% a 94,9% nas ações |
| **Não perturbe** | Anuais pouco ativos | dentro do monitoramento | Contato aumentou a saída: 28,3% com o desafio contra 8,6% sem contato |
| **Monitorar** | Demais pagantes | 10.535 | Risco abaixo do corte; alerta se a frequência de treino cair |

Somas: 1.963 + 2.255 + 10.535 = 14.753.

Sugestão adicional para o critério de alinhamento (20%): mostrar no slide que o perfil muda o tom do convite que o app gera em `app/gemini.py` — "direto e energético" para o Atleta ao Ar Livre, "prático e encorajador" para o Praticante Indoor Regular e "acolhedor, sem cobrança" para o Hábito Fraco. É o que a rubrica chama de segmentos que retroalimentam o briefing da IA generativa.

## 2. Slide 3 · Caminho A × Caminho B nas quatro dimensões pedidas

O guia pede uma "comparação estruturada" em impacto financeiro, prazo, risco e posicionamento frente ao Strava. Hoje está em texto corrido. Proposta de tabela:

| Dimensão | A · Desconto no cancelamento | B · Convite para treinar agora |
|---|---|---|
| **Alcance** | Só quem paga pelo site: 739 dos 1.963 elegíveis | Os 1.963 elegíveis (981 recebem, 982 ficam como controle) |
| **Impacto financeiro (3 meses)** | Custo de R$ 959 (R$ 600 de operação + 10 cupons de R$ 35,91); saldo de −R$ 439 | Custo de R$ 1.202 (R$ 1.200 de equipe + R$ 2 de IA); saldo de +R$ 656 se a retenção subir 2 pontos; −R$ 1.202 se não subir |
| **Prazo** | Tela pronta na semana 1; o efeito depende de a pessoa pedir o cancelamento | Envio na semana 1; leitura do resultado em 60 dias (semanas 9 e 10) |
| **Risco** | Pagar o desconto de quem ficaria de qualquer jeito | Incomodar e provocar descadastro; uma onda só detecta efeitos ≥ 4,8 pontos |
| **Frente ao Strava** | O Strava pode igualar um desconto | Diferencia pela variedade (percursos ao ar livre e aulas em casa) e pela personalização, o mesmo terreno em que o Strava investe (Athlete Intelligence, compra do Runna) |

## 3. Slide 4 · Qual erro custa mais (deliberação 3)

O slide justifica o corte de 20% pelo tempo de revisão. Falta dizer qual erro é mais caro, que é a pergunta da deliberação 3:

- **Falso positivo** (convite para quem não ia sair): cerca de **R$ 1,23** por convite (R$ 1.202 ÷ 981).
- **Falso negativo** (deixar de fora quem sai): cerca de **R$ 94,72** de margem em três meses (R$ 31,57 × 3), sem contar o CAC de R$ 118 para repor o cliente.

Deixar alguém de fora custa cerca de 77 vezes mais que um alarme falso. Por isso faz sentido um corte baixo. O limite para não descer mais é a revisão humana dos textos: a 15%, sobram 24 segundos por mensagem. Em julho, o corte de 20% teve 1.537 falsos positivos e 285 falsos negativos.

## 4. Slides 3 e 5 · O que uma onda consegue provar

Com 981 tratados e 982 controles e perda de referência de 17,5%, o menor efeito detectável é de cerca de 4,8 pontos (poder de 80%, alfa de 5%). Para confirmar 2 pontos seriam necessários cerca de 5.700 clientes por braço, perto de seis ondas do tamanho atual. Sugiro dizer isso ao Conselho: a primeira onda mede viabilidade, custo e sinais de dano, e não prova os 2 pontos.

## 5. Pontos para o grupo conferir

1. **Saldo do Caminho A.** Pela margem de R$ 31,57, cinco saídas evitadas em três meses dariam R$ 473,61 − R$ 959 = −R$ 485. O slide traz −R$ 439. Pode ser a margem maior do pagamento pelo site; vale confirmar na aba Caminho_A_vs_B.
2. **Cupom proativo.** No recorte de score ≥ 20% da campanha de agosto, o cupom enviado a todos reduziu a perda em 8,6 pontos (p ajustado 0,003), mais que o desafio (7,0 pontos; p ajustado 0,034). O Conselho pode perguntar por que não um cupom proativo. A resposta está no notebook 16: o cupom não se paga ao custo do enunciado (precisaria evitar 16 saídas por 100 clientes e evitou 9). Vale ter essa resposta pronta.

## Fontes

- Slides: `src/conselho_v1.html`
- Carteira e elegíveis: `saidas/semana10/resumo_carteira_v1.json` e `notebooks/21_fechamento_semana10_v1.md`
- Cortes e erros de julho: `saidas/semana10/cortes.csv`
- Economia por corte: `saidas/semana10/economia_cortes.csv`
- Campanha por faixa de score: `saidas/semana10/uplift_xgb.csv`
- Renovação desligada e anuais na campanha: `notebooks/16_base_completa_artefato2.md` e slide 6
- Tom por perfil: `app/gemini.py`
- Critérios: Guia de Projeto do Módulo 2 e `docs/instrucoes_artefato_negocios_semana10.md`

> **Nota de 20/12/2026 (ADR 035).** A comparação "77 vezes" saiu do deck: ela tratava toda saída fora da lista como margem perdida, sem considerar a chance de o convite reter. O slide 4 passou a usar o valor esperado (R$ 1,23 por convite contra R$ 1,89 de margem esperada com 2 pontos). O texto original acima foi preservado como registro da contribuição.
