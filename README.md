# Áureo Watches

Áureo é um projeto acadêmico de uma marca fictícia de relógios. A vitrine apresenta as coleções **Heritage**, **Prestige** e **Chronos**. O visitante pode filtrar os modelos, ampliar a foto de cada peça e consultar preço, acabamento e pulseira. Para enviar uma pergunta à marca, ele cria uma conta ou entra com e-mail e senha.

O catálogo fica no HTML da vitrine. O Flask cuida do cadastro, da sessão e do formulário de contato. O MySQL guarda as contas e as mensagens recebidas. O fluxo termina com a confirmação de que a mensagem foi registrada no banco.

## Requisitos

- Git para clonar o repositório, ou o ZIP disponível em **Code → Download ZIP** no GitHub.
- Python com `pip` e `venv`. A configuração local foi validada com Python 3.14.
- MySQL Server em execução. O projeto foi validado com MySQL 8.0. Use o MySQL Workbench ou o cliente de terminal `mysql` para executar o SQL.
- Um navegador. O Flask também serve o HTML, o CSS, o JavaScript e as imagens.

## 1. Baixar o projeto

```sh
git clone https://github.com/Matheus-GoncalvesSptech/Aureo-Watches.git
cd Aureo-Watches
```

Se baixou o ZIP, extraia o conteúdo e abra o terminal na pasta que contém `app.py`. Execute os próximos comandos a partir dessa pasta.

## 2. Instalar as dependências

**Windows · PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

Se o Windows reconhecer o comando `py` em vez de `python`, crie o ambiente com `py -m venv .venv`.

**Linux ou macOS · Bash/Zsh**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Os comandos deste guia usam diretamente o Python do ambiente virtual. As dependências incluem Flask, python-dotenv e o conector oficial do MySQL para Python. [Ver requirements.txt](requirements.txt)

## 3. Criar o banco no MySQL

No Workbench, conecte-se ao servidor com uma conta que possa criar bancos e tabelas. Abra o arquivo `banco/criacao.sql` em **File → Open SQL Script** e execute o script inteiro. Pelo cliente `mysql`, inicie a sessão na pasta do projeto e execute `SOURCE banco/criacao.sql` no prompt do MySQL. [Abrir o script de criação](banco/criacao.sql)

O script cria o banco `aureo_watches`. Para conferir o resultado, execute:

```sql
USE aureo_watches;
SHOW TABLES;
```

| Tabela | Conteúdo |
| --- | --- |
| `usuarios` | ID, e-mail único, hash da senha e data de criação da conta. |
| `mensagens_contato` | ID, texto, data de envio e `usuario_id`, chave estrangeira que identifica o autor. |

A aplicação precisa de permissão para consultar e inserir registros nesse banco. Se quiser criar um usuário exclusivo para a aplicação local, execute o exemplo abaixo como administrador do MySQL, substituindo a senha antes de executar.

```sql
CREATE USER 'aureo_app'@'localhost' IDENTIFIED BY 'SUBSTITUA_POR_UMA_SENHA';
GRANT SELECT, INSERT ON aureo_watches.* TO 'aureo_app'@'localhost';
```

## 4. Configurar a conexão e a sessão

As credenciais do MySQL são usadas pelo servidor. Os visitantes criam suas próprias contas no site. A chave `AUREO_SECRET_KEY` assina o cookie de sessão e deve permanecer estável entre reinicializações.

### Windows

O projeto lê o arquivo **`%LOCALAPPDATA%\AureoWatches\.env`**, fora da pasta do repositório. No PowerShell, gere uma chave aleatória e abra o arquivo de configuração:

```powershell
.\.venv\Scripts\python -c "import secrets; print(secrets.token_hex(32))"
New-Item -ItemType Directory -Force "$env:LOCALAPPDATA\AureoWatches" | Out-Null
notepad "$env:LOCALAPPDATA\AureoWatches\.env"
```

Na primeira configuração, copie o exemplo abaixo para o arquivo, preencha o usuário e a senha do MySQL e cole a chave gerada. Se já houver uma configuração, preserve a chave existente. Salve o arquivo com o nome exato `.env` (no Bloco de Notas, escolha **Todos os arquivos** se aparecer a opção de tipo).

```dotenv
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=aureo_app
MYSQL_PASSWORD='SUA_SENHA_DO_MYSQL'
AUREO_SECRET_KEY=COLE_A_CHAVE_GERADA
```

### Linux ou macOS

Defina as variáveis na mesma sessão do terminal em que vai iniciar o Flask. O exemplo usa Bash ou Zsh e lê a senha sem exibi-la.

```sh
export MYSQL_HOST=127.0.0.1
export MYSQL_PORT=3306
export MYSQL_USER=aureo_app
printf 'Senha do MySQL: '
read -rs MYSQL_PASSWORD
printf '\n'
export MYSQL_PASSWORD
export AUREO_SECRET_KEY="$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(32))')"
```

Esses valores duram até o encerramento do terminal. Para reutilizar a configuração, guarde os valores em um arquivo privado fora do repositório e carregue-os na sessão antes de iniciar o site. Gerar outra chave encerra a validade das sessões anteriores.

Em ambos os sistemas, ajuste o host e a porta se o seu MySQL usar outros valores. Variáveis já definidas no ambiente têm prioridade sobre o arquivo local. Em HTTP local, deixe `AUREO_HTTPS` sem definir. O valor `1` habilita cookies de sessão exclusivos para HTTPS.

## 5. Iniciar o site

**Windows**

```powershell
.\.venv\Scripts\python -m flask --app app run
```

**Linux ou macOS**

```sh
.venv/bin/python -m flask --app app run
```

Com o terminal aberto, acesse **[http://127.0.0.1:5000](http://127.0.0.1:5000)**. Use esse endereço para testar cadastro, login e contato. Para encerrar o servidor, pressione `Ctrl+C`. Reinicie-o depois de alterar as configurações.

## Testar o fluxo completo

1. Na vitrine, filtre uma coleção e clique na foto de um relógio para abrir os detalhes.
2. Clique em **Entrar em contato**. Como visitante, você será direcionado ao login. Escolha **Criar uma conta**, informe um e-mail e crie uma senha de 8 a 128 caracteres.
3. O cadastro inicia a sessão e abre o formulário. Envie uma mensagem de até 4.000 caracteres e confira a confirmação **Sua mensagem foi registrada**.
4. Volte à vitrine. Os botões **Entrar** e **Criar conta** ficam ocultos enquanto a sessão estiver ativa. Abra **Contato**, clique em **Sair da conta** e acesse novamente com as credenciais que cadastrou.

Para conferir a gravação pelo Workbench, a consulta abaixo mostra as mensagens mais recentes com o e-mail de quem as enviou.

```sql
SELECT m.criada_em, u.email, m.mensagem
FROM aureo_watches.mensagens_contato AS m
JOIN aureo_watches.usuarios AS u ON u.id = m.usuario_id
ORDER BY m.id DESC
LIMIT 10;
```

## Onde encontrar cada parte

| Caminho | Responsabilidade |
| --- | --- |
| [index.html](index.html) | Vitrine, coleções e dados das peças. |
| [js/vitrine.js](js/vitrine.js) | Filtros, detalhes dos relógios e comportamento da prévia local. |
| [css/](css/) e [img/](img/) | Estilos responsivos, marca e fotografias do catálogo. |
| [app.py](app.py) | Rotas Flask, autenticação, proteção dos formulários e acesso ao MySQL. |
| [templates/atendimento.html](templates/atendimento.html) | Formulários de cadastro, login e contato. |
| [banco/criacao.sql](banco/criacao.sql) | Criação do banco, das tabelas e da relação entre contas e mensagens. |

## Problemas comuns

| Sintoma | Como resolver |
| --- | --- |
| `ModuleNotFoundError` ao iniciar | Execute a instalação do passo 2 e inicie o Flask com o executável da mesma `.venv`. |
| `KeyError: 'AUREO_SECRET_KEY'` | Confira o nome da variável e o local da configuração. No Windows, verifique se o arquivo foi salvo como `.env` e se há uma extensão `.txt` adicional. |
| Erro 500 ao cadastrar ou entrar | Leia o erro no terminal do Flask. Se o MySQL indicar `Access denied` (1045), confira as credenciais e reinicie o Flask. Se indicar banco ou tabela inexistente, execute o SQL do passo 3 no servidor configurado. |
| Falha de conexão com o MySQL | Confirme que o serviço MySQL está em execução e teste no Workbench com o mesmo host, porta e usuário usados pela aplicação. |
| A página inicial abre, mas o login fica inacessível | Inicie o Flask e abra o endereço do passo 5. Uma prévia estática sozinha só exibe a vitrine. |
| Formulário expirado após reiniciar | Recarregue a página para obter um novo formulário e confira se o navegador aceita o cookie de sessão. |
