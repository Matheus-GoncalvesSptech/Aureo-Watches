# Aureo-Watches

## Executar com login e contato

1. No MySQL Workbench, abra e execute o arquivo [banco/criacao.sql](banco/criacao.sql). Ele cria o banco `aureo_watches` e as tabelas `usuarios` e `mensagens_contato`.
2. Na pasta do projeto, instale as dependências em um ambiente Python local usando o PowerShell.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python -m pip install -r requirements.txt
   ```

3. As configurações locais ficam em `%LOCALAPPDATA%\AureoWatches\.env`, fora da pasta do projeto. Para editar, execute:

   ```powershell
   notepad "$env:LOCALAPPDATA\AureoWatches\.env"
   ```

   Preencha `MYSQL_USER` e `MYSQL_PASSWORD` com suas credenciais do Workbench. Confira `MYSQL_HOST` e `MYSQL_PORT` e preserve a chave `AUREO_SECRET_KEY` gerada para esta máquina. Em uma nova máquina, crie o arquivo com esses cinco campos e gere uma chave com `python -c "import secrets; print(secrets.token_hex(32))"`. Variáveis já exportadas no terminal têm prioridade sobre o arquivo.

4. Inicie o site em um novo PowerShell na pasta do projeto. Reinicie o servidor após editar o arquivo.

   ```powershell
   .\.venv\Scripts\python -m flask --app app run
   ```

5. Abra <http://127.0.0.1:5000> e clique em **Entrar em contato**. Após entrar ou criar uma conta, o visitante pode enviar uma mensagem. A confirmação aparece depois que o MySQL grava a mensagem.

Em hospedagem, configure uma chave secreta persistente, sirva a aplicação Flask por HTTPS e defina `AUREO_HTTPS=1` para restringir o cookie de sessão ao HTTPS.
