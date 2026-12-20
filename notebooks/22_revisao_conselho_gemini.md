# 22 · Revisão de linguagem do Conselho e validação do Gemini

17/12/2026 · case v1 · dev

O Conselho acompanha um caso existente para ligar os dados à decisão. O roteiro continua com seis telas, começando pela queda de frequência e passando por perfil, alternativa, corte, economia e contingência. As fórmulas financeiras e os resultados estatísticos permanecem iguais.

Para reproduzir a abertura, usar as tabelas Prata por meio de `consolidar_semana5.fontes()`. Atribuir os atributos no corte de 30/09, ordenar pelo ID de origem e usar a posição 5.196, como em `preparar_app.py`. Conferir que o valor de treinos/mês coincide com V05196 da carteira. Contar as atividades desse ID por mês no campo `inicio_dt_br` até o corte. O resultado é 13 em agosto e três em setembro. O último treino ocorreu três dias antes do fim do mês. Não há nova identificação pessoal na apresentação.

O teste do Gemini usa somente perfis fictícios. Seguir [o roteiro](../saidas/semana10/04_Validar_Gemini.md). A chave fica no ambiente do processo ou na sessão. Conferir o contexto, a indicação de geração nova, as mensagens e o custo. O arquivo baixado pelo app é a evidência da chamada.

Igor dispensou a busca dos registros das aulas de 24/11 e 26/11. Essa mudança de escopo está registrada na ADR 034 e no plano da entrega.


Na conferência da interface, o Gemini respondeu a duas chamadas novas. D001 consumiu 564 tokens, com custo estimado de R$ 0,0011055. D004 consumiu 586 tokens, a R$ 0,001211375. Total estimado de R$ 0,002316875.

O texto A de D004 anunciou uma sequência curta de mobilidade disponível no aplicativo. O contexto enviado não confirma essa disponibilidade. A revisão recomenda descartá-lo até conferência do catálogo. D001 gerou dois convites compatíveis com o perfil externo. Em D005 e D002, o botão de geração ficou ausente, conforme a política.

A conferência utilizou a interface com dados fictícios. Os downloads originais e as capturas estão na pasta local de execução. [O registro de chamadas](../saidas/semana10/validacao_gemini_1712.json) documenta contexto, texto, uso de tokens e origem da sessão. Não alteramos a evidência anterior que aparece na apresentação e nos anexos.

Conferimos as seis páginas renderizadas, a navegação, a simulação de permanência e o botão da mensagem no HTML. O ZIP atualizado passou pela conferência de integridade. O atalho preparou os seis perfis a partir de uma extração nova, sem .env na cópia.
