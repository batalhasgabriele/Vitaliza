# Conferir o Gemini no aplicativo

A demonstração usa seis perfis fictícios e o mesmo classificador treinado da entrega. A chave do Gemini serve para gerar textos novos. O modelo preditivo funciona sem ela.

Na raiz do projeto ou do ZIP extraído, abra **Iniciar Demonstracao.cmd**. O aplicativo ficará em http://127.0.0.1:8503. O script usa o ambiente .venv e a chave GEMINI_API_KEY do .env local, quando disponível. Também é possível inserir a chave no campo da sessão. A pasta de demonstração contém apenas os seis exemplos e as métricas agregadas.

1. Na fila **Prevenção**, selecione **D001**. Confira Atleta ao Ar Livre, score de 36,9% e corte de 20%.
2. Abra **Conferir dados enviados ao Gemini ao gerar**. O perfil e os sinais do modelo devem estar presentes. Não há identificador de cliente no briefing.
3. Clique em **Gerar duas mensagens com Gemini**. Aguarde a indicação **Gerado nesta sessão com Gemini**. A indicação **Exemplo salvo** mostra uma chamada anterior.
4. Confira as duas mensagens. Elas devem combinar com um treino ao ar livre, ter até 120 caracteres e não inventar desconto, condição de saúde, local ou preferência pessoal.
5. Use **Salvar exemplo para revisão** para baixar o texto, o contexto e a contagem de tokens. Capture também a ficha com perfil, score e indicação de geração na sessão.
6. Repita com **D004**, do perfil indoor. O convite deve acompanhar essa mudança. Em **D005**, na fila Recuperação, o botão de geração não deve aparecer porque a renovação está desligada.

Uma resposta pode passar pelas verificações automáticas e ainda precisar de correção. Uma oferta inventada ou uma preferência presumida reprova o texto. A integração só está conferida quando a chamada funciona, usa o contexto correto e produz uma opção adequada para revisão.

Não é necessário usar um cliente da carteira para testar a integração. O anexo da entrega identifica separadamente os três casos da carteira e o exemplo sintético gerado pelo Gemini. O app não envia notificações aos assinantes.
