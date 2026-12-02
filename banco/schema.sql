CREATE TABLE IF NOT EXISTS clientes (
    id serial PRIMARY KEY,
    nome text NOT NULL,
    telefone text NOT NULL,
    endereco text NOT NULL,
    email text NOT NULL UNIQUE,
    senha text NOT NULL  -- hash, nunca a senha pura
);

CREATE TABLE IF NOT EXISTS produtos (
    codigo text PRIMARY KEY,
    nome text NOT NULL,
    descricao text NOT NULL,
    preco numeric(12, 2) NOT NULL CHECK (preco >= 0)
);

CREATE TABLE IF NOT EXISTS pedidos (
    id serial PRIMARY KEY,
    data date NOT NULL DEFAULT CURRENT_DATE,
    cliente_id integer NOT NULL REFERENCES clientes (id),
    total numeric(30, 2) NOT NULL CHECK (total >= 0)
);

-- N:N entre pedidos e produtos, com a quantidade e o preço do dia da compra.
CREATE TABLE IF NOT EXISTS itens_pedido (
    pedido_id integer NOT NULL REFERENCES pedidos (id),
    produto_codigo text NOT NULL REFERENCES produtos (codigo),
    quantidade integer NOT NULL CHECK (quantidade > 0),
    preco_unitario numeric(12, 2) NOT NULL CHECK (preco_unitario >= 0),
    PRIMARY KEY (pedido_id, produto_codigo)
);
