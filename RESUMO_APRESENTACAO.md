# Hamburgueria — resumo para a apresentação

## 1. O que é

Sistema web de uma hamburgueria com dois perfis:

- **Cliente:** cria conta, entra, monta o pedido no cardápio e finaliza a compra.
- **Administrador:** vê o histórico de todos os pedidos e cadastra, edita e exclui os itens do cardápio.

Cardápio: **3 hambúrgueres** (X-Burger R$ 22,90 · X-Salada R$ 25,90 · X-Bacon R$ 28,90) e
**2 refrigerantes** (Coca-Cola lata R$ 6,50 · Guaraná Antarctica lata R$ 6,00).

## 2. Tecnologias

| Camada      | O que usamos |
|-------------|--------------|
| Banco       | **PostgreSQL 19** |
| Back-end    | **Python** com **Flask** (rotas que ligam as telas ao banco) |
| Acesso ao banco | `psycopg` 3 com **SQL escrito à mão** (sem ORM) |
| Telas       | **HTML** (templates Jinja) + CSS próprio + um pouco de JavaScript (carrinho) |
| Configuração | `.env` com os dados de conexão e o login do admin (`python-dotenv`) |

## 3. Modelo de dados (4 tabelas)

```
CLIENTES 1 ──── N PEDIDOS 1 ──── N ITENS_PEDIDO N ──── 1 PRODUTOS
```

| Tabela | Chave | Destaques |
|--------|-------|-----------|
| `clientes` | `id` (serial) | `email` **UNIQUE**; senha guardada como **hash** |
| `produtos` | `codigo` (texto, ex.: `XBACON`) | `preco` com **CHECK (preco >= 0)** |
| `pedidos` | `id` (serial) | **FK** `cliente_id`; `data` com DEFAULT `CURRENT_DATE`; `total` ≥ 0 |
| `itens_pedido` | **PK composta** (`pedido_id`, `produto_codigo`) | Tabela associativa do **N:N** entre pedidos e produtos, com atributos próprios: `quantidade` > 0 e `preco_unitario` |

**Por que `preco_unitario` fica no item?** Guarda o preço do dia da compra. Se o cardápio mudar de
preço depois, os pedidos antigos continuam com o valor certo.

## 4. Conceitos de banco que aparecem no código

1. **Restrições:** PK, FK, UNIQUE, NOT NULL e CHECK em `banco/schema.sql`. O banco recusa dado
   errado mesmo que o Python deixe passar.
2. **Transação (tudo ou nada):** em `banco/pedidos.py`, o pedido, os itens e o total são gravados
   dentro do mesmo `with conectar()`. Se um item for inválido, acontece **ROLLBACK** e nada fica salvo.
3. **INSERT … SELECT:** o item é inserido pegando o preço direto da tabela `produtos`. O preço
   **não vem do navegador**, então o cliente não consegue alterar o valor.
4. **UPDATE com subconsulta:** o `total` do pedido é calculado no banco com
   `SUM(quantidade * preco_unitario)`.
5. **JOIN de 4 tabelas + GROUP BY + HAVING:** o histórico de pedidos junta pedidos, clientes, itens
   e produtos. O `string_agg` junta os itens numa linha só, e o `HAVING` faz a busca por número,
   cliente ou produto.
6. **ILIKE:** busca sem diferenciar maiúsculas e minúsculas no cardápio e no histórico.
7. **Parâmetros `%s`:** nenhum SQL é montado concatenando texto do usuário, o que protege contra
   **SQL injection**.

## 5. Segurança

- Senhas com **PBKDF2-SHA256 + sal aleatório** (`utilitarios/senha.py`). Nem quem abre o banco vê a senha.
- Login pela **sessão do Flask**: cookie `HttpOnly` assinado com a `FLASK_SECRET_KEY`, que ninguém consegue falsificar.
- Cada rota confere o perfil com o decorador `@exige(...)` (`app.py`): o cliente não abre as páginas do admin, e o contrário também vale.
- O Jinja escapa todo texto mostrado na tela, o que impede que alguém injete HTML.
- O admin não fica no banco: email e senha dele estão no `.env`, que não vai para o Git.

## 6. Organização do código

```
app.py         ponto de entrada e rotas Flask: recebem as requisições, controlam login e
               permissões (--inicializar cria as tabelas)
banco/         tudo que fala com o PostgreSQL (SQL fica aqui)
templates/     as telas em HTML (Jinja)
static/        CSS e JavaScript
utilitarios/   formatação de dinheiro e hash de senha
```

Fluxo de uma requisição: **navegador → rota Flask (app.py) → banco/*.py (SQL) → templates/*.html → navegador**.

## 7. Roteiro de demonstração (≈ 5 min)

1. Mostrar `schema.sql` e explicar as 4 tabelas e o N:N.
2. Abrir http://127.0.0.1:8000, **criar uma conta** de cliente.
3. No cardápio, adicionar 2 X-Bacon + 1 Coca, usar o + e −, **finalizar**: aparece "Pedido #N registrado".
4. Sair e entrar como **admin**: o pedido aparece no histórico com cliente, endereço, itens e total.
5. Em "Itens do cardápio", **mudar o preço** do X-Bacon e mostrar que o pedido antigo manteve o preço antigo.
6. No psql ou na extensão do VS Code, rodar `SELECT * FROM itens_pedido;` e mostrar o `preco_unitario`.
7. (Extra) Tentar excluir um produto que já foi vendido: o banco recusa por causa da **FK**.

## 8. Perguntas que a professora pode fazer

- **Por que `itens_pedido` tem chave composta?** Um produto só aparece uma vez por pedido; a
  quantidade fica na coluna `quantidade`.
- **O que acontece se der erro no meio do pedido?** ROLLBACK: o pedido inteiro é desfeito.
- **Por que guardar o preço no item se ele já está no produto?** Para manter o histórico (seção 3).
- **Como evitam SQL injection?** Parâmetros `%s` do psycopg.
- **Por que não guardar a senha pura?** Se o banco vazar, as senhas continuam protegidas pelo hash.

## 9. Limitações (melhorias futuras)

- Não há controle de **estoque**, **status** do pedido (aberto/pago/cancelado) nem tabela de **pagamento**.
- Não há **categorias** como tabela: hambúrguer e refrigerante ficam no mesmo cadastro.
- O endereço é um campo de texto do cliente, sem tabela própria (o cliente tem só um).
- `data` guarda só o dia, não a hora.
- Os formulários não têm token CSRF (a proteção é só o cookie `SameSite=Lax`).
