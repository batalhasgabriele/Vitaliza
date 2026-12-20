# 21 · Conferência da entrega da Semana 10

17/12/2026 · dev · preparação local do G09 · case v1

## Pergunta e conclusão

O que muda ao aplicar o mesmo classificador na campanha e no aplicativo? O resultado do recorte a partir de 20% muda. A decisão financeira é estável porque a premissa de ganho de dois pontos é externa ao estimador. Não houve alteração na Bronze, na carteira processada nem no modelo.

## Como reproduzir as contas com os arquivos públicos

Extraia o ZIP em uma pasta separada, instale as dependências completas e execute [18_semana10.ipynb](18_semana10.ipynb) na ordem. O pacote inclui os agregados de entrada e os gráficos. Os números em `resumo_carteira_v1.json` do ZIP são apenas a receita média e os totais da fila por perfil.

| Fato | Conferência |
|---|---|
| Carteira | 6.928 externos, 5.253 indoor e 2.572 de hábito fraco. Os 1.963 elegíveis se repartem em 1.454, 434 e 75. Os demais são 2.255 em recuperação e 10.535 em monitoramento. |
| Churn histórico | Reconstituir o denominador de cada perfil com VP + FP + FN + VN em erros_perfil.csv. Em julho foram 369/3.015, 220/2.371 e 23/123. Não dividir as perdas de julho pelos volumes de setembro. |
| Campanha | Subtrair a perda do desafio 54/438 da perda no controle 83/430. O resultado é 6,9736 pontos. IC nominal de 2,1366 a 11,8105 e p ajustado de 0,0339 na família de nove comparações. O teste original dos mensais ligados usa outra família de 36 comparações. |
| Fila e custo | Na fila mensal com renovação ligada, 739 dos 1.963 pagam na web. Em B, 981 tratados e 982 controles antes de exclusões. 20 horas a R$ 60 e uma provisão de R$ 1,996335 de IA. |
| Retorno | 981 × 0,02 × (35,774111 − 4,20) × 3 − 1.201,996335 = R$ 656,46. Em um mês o saldo é −R$ 582,51. O efeito mínimo detectável aproximado é 4,81 pontos. |

## Procedência dos 48 itens

A célula de extração do notebook salvo em `7ed04ac` traz acerto, positivos, erros e custo agregado por fonte. As taxas recuperadas correspondem à contagem inteira mais próxima em 12 avaliações por fonte. Os custos são os exibidos naquela saída e podem divergir em centavos da multiplicação de valores unitários já arredondados. A última execução local de preparação não preencheu nenhum rótulo humano.

Verificamos 58.462 textos de entrada, 119.187 posts, 4.422 tickets com texto e 13.047 imagens na fotografia de setembro. Para reauditar os itens, recorrer ao ambiente restrito que fez a medição. O teste ajustado de posts reutiliza a própria amostra.

## Reconstrução por quem possui as fontes autorizadas

1. Preparar a Prata com o fluxo de engenharia existente. Na raiz, executar com o interpretador do projeto os scripts `src/avaliar_modelos.py`, `src/preparar_app.py`, `src/uplift_campanha_artefato2.py`, `src/validar_politica_v1.py`, `src/validacao_final.py`, `src/auditar_piloto.py` e `src/experimentos_aula5_8.py`. Se já houver modelo congelado e carteira validados, conservar esses arquivos para reproduzir a mesma avaliação.
2. Preservar os dois CSVs de extração, os exemplos de Gemini e as capturas revisadas. O script de exemplos chama a API com perfis sintéticos. Uma execução nova pode alterar mensagens, consumo, telemetria e captura. Conferir tudo antes de substituir a evidência. Nunca apontar o preparo da carteira para o diretório da demonstração extraída.
3. Reexecutar o notebook, gerar a planilha com `python src/gerar_roi_semana10.py` e salvar o recálculo em Excel. Conferir o saldo central, o intervalo de equilíbrio e a taxa de agosto. O arquivo de fontes das faixas é `uplift_xgb.csv`.
4. Editar o roteiro em `src/conselho_v1.html` e os anexos em `saidas/semana10/03_Anexos.md`. Executar `python src/renderizar_semana10.py` com Edge local e Playwright. Inspecionar as seis telas e as cinco páginas de anexos.
5. Executar `python -m pytest -q tests` e `python src/pacote_semana10.py`. Usar uma extração limpa para repetir os testes do pacote, executar o notebook sem a carteira, conferir a mensagem gravada e os seis pedidos do Postman.

O teste do pacote não valida o desempenho futuro, a fala dos alunos nas aulas de novembro, a concordância coletiva ou a submissão. Essas verificações seguem no [painel da Semana 10](../docs/plano_entrega_semana10.md).

## Resultado dos testes em 17/12

- Passaram 61 testes no projeto e 25 na cópia extraída. Os 25 fazem parte do conjunto do projeto.
- As nove células de cálculo rodaram em uma extração limpa. O Streamlit abriu sem chave e exibiu a prévia sintética e o saldo esperado.
- Executamos as seis requisições da coleção Postman contra o cliente de teste do FastAPI. Quatro retornaram 200. A consulta inexistente retornou 404 e o contrato incoerente retornou 422.
- Recalculamos a planilha em Excel. As quatro abas ficaram sem erros de fórmula. Reduzir a permanência para um mês e zerar o ganho reproduziu os cenários de perda e de ausência de retorno.
- Conferimos as seis telas do Conselho, as cinco páginas de anexos e o botão de sensibilidade do HTML. O ZIP de 80 entradas foi conferido contra os hashes e os arquivos da pasta de entrega.
- A execução com Gemini utilizou perfis fictícios. A avaliação de segurança impediu enviar um briefing da carteira. A captura do caso V05196 foi feita exclusivamente com a prévia local por regras.
