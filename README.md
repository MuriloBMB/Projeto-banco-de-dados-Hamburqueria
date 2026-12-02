# Hamburgueria

Sistema web em Python com PostgreSQL. O cliente entra, vê o cardápio e finaliza a compra; o
administrador vê o histórico de pedidos e cadastra os itens do cardápio. Baseado no modelo
[av3PETSHOP](https://github.com/bernardosdbc/av3PETSHOP), com o tema trocado para hamburgueria.

## Executar (Windows / PowerShell)

Com o PostgreSQL ligado:

```powershell
# 1. Criar o banco (só na primeira vez; pede a senha do postgres)
& "C:\Program Files\PostgreSQL\19\bin\createdb.exe" -U postgres hamburgueria

# 2. Configurar: copie .env.exemplo para .env e preencha PGPASSWORD (senha do postgres),
#    FLASK_SECRET_KEY (texto aleatório) e ADMIN_EMAIL / ADMIN_SENHA (login do administrador)

# 3. Ambiente Python (só na primeira vez)
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# 4. Criar as tabelas (só na primeira vez) e abrir o servidor
.venv\Scripts\python.exe app.py --inicializar
.venv\Scripts\python.exe app.py
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000). **Ctrl+C** encerra o servidor.
No VS Code também dá para rodar com **F5** (configuração "Hamburgueria").

## Dados de teste

Para testar com dados prontos (2 clientes, 5 produtos e 2 pedidos), rode uma vez com o banco vazio:

```powershell
& "C:\Program Files\PostgreSQL\19\bin\psql.exe" -U postgres -1 -v ON_ERROR_STOP=1 -d hamburgueria -f banco/massa_teste.sql
```

Clientes de teste: `ana@email.com` e `bruno@email.com`, os dois com a senha `123456`.

## Como usar

- **Login (/login):** entra com email e senha, ou cria uma conta de cliente (nome, telefone,
  endereço de entrega, email e senha).
- **Cliente → Cardápio:** vê os itens, monta o pedido (quantidade com + e −) e clica em
  *Finalizar compra*. O pedido fica no nome de quem está logado. O preço gravado é o do cardápio
  no momento da compra, e o pedido inteiro é desfeito se algum item for inválido.
- **Admin → Histórico de pedidos:** todos os pedidos, com cliente, telefone, endereço, itens e total.
- **Admin → Itens do cardápio:** adicionar, editar, excluir e buscar hambúrgueres e bebidas.

As senhas dos clientes são guardadas como hash, nunca puras. O admin não fica no banco: o email
e a senha dele estão no `.env`. O login fica na sessão do Flask (um cookie assinado com a
`FLASK_SECRET_KEY`).

## Estrutura do projeto

**Flask** liga as telas (HTML com Jinja) ao back-end, o driver `psycopg` fala com o PostgreSQL e
o `python-dotenv` lê o `.env`.

```
app.py               ponto de entrada e rotas Flask: recebem o formulário, chamam o banco/
                     e devolvem a tela (--inicializar cria as tabelas)
banco/               tudo que fala com o PostgreSQL
    conexao.py         conecta ao banco (lê o .env) e cria as tabelas
    contas.py          entrar e criar conta
    produtos.py        listar, buscar, salvar e excluir itens do cardápio
    pedidos.py         registrar pedido e listar o histórico
    schema.sql         as tabelas
    massa_teste.sql    dados de teste
templates/           as telas em HTML (Jinja); cada uma é uma página completa
    login.html         entrar e criar conta
    cardapio.html      cardápio e resumo do pedido (cliente)
    pedidos.html       histórico de pedidos (admin)
    produtos.html      itens do cardápio (admin)
    erro.html          aviso quando o banco de dados falha
static/
    estilo.css         visual
    carrinho.js        botões Adicionar, + e − do resumo
utilitarios/
    formato.py         formata dinheiro
    senha.py           hash e conferência de senha
```

## Diagrama entidade-relacionamento

```mermaid
erDiagram
    CLIENTE ||--o{ PEDIDO : faz
    PEDIDO ||--|{ ITEM_PEDIDO : contem
    PRODUTO ||--o{ ITEM_PEDIDO : compoe

    CLIENTE {
        integer id PK
        text nome
        text telefone
        text endereco
        text email UK
        text senha
    }
    PRODUTO {
        text codigo PK
        text nome
        text descricao
        numeric preco
    }
    PEDIDO {
        integer id PK
        date data
        integer cliente_id FK
        numeric total
    }
    ITEM_PEDIDO {
        integer pedido_id PK, FK
        text produto_codigo PK, FK
        integer quantidade
        numeric preco_unitario
    }
```
