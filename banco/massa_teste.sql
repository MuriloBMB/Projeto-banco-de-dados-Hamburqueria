-- Dados de teste (veja o README). Os dois clientes entram com a senha 123456.

INSERT INTO clientes (nome, telefone, endereco, email, senha) VALUES
    ('Ana Souza',  '(71) 99999-1111', 'Rua das Flores, 100 - Centro', 'ana@email.com',
     '58926990ced48e3283cc66a6ca5d3e55$1a69f2c9118b7b78a0d539e5f830c1bb1833de612ebae6e2a28bc0d05b7d329d'),
    ('Bruno Lima', '(71) 98888-2222', 'Rua do Sol, 45 - Pituba',      'bruno@email.com',
     'c55107ceba4076b640e9c6b72410d5a0$7b53bdec0258947bb9f6074f8692df47dddcf01d50831e674ad46403fe16cc9f');

INSERT INTO produtos (codigo, nome, descricao, preco) VALUES
    ('XBURGER', 'X-Burger',                       'Pão, hambúrguer 150 g e queijo',                22.90),
    ('XSALADA', 'X-Salada',                       'Pão, hambúrguer 150 g, queijo, alface e tomate', 25.90),
    ('XBACON',  'X-Bacon',                        'Pão, hambúrguer 150 g, queijo e bacon',         28.90),
    ('COCA',    'Coca-Cola lata 350 ml',          'Refrigerante gelado',                            6.50),
    ('GUARANA', 'Guaraná Antarctica lata 350 ml', 'Refrigerante gelado',                            6.00);

-- Ana: 2x X-Bacon + 2x Coca = 70,80
INSERT INTO pedidos (cliente_id, total) VALUES
    ((SELECT id FROM clientes WHERE email = 'ana@email.com'), 70.80);
INSERT INTO itens_pedido (pedido_id, produto_codigo, quantidade, preco_unitario) VALUES
    ((SELECT max(id) FROM pedidos), 'XBACON', 2, 28.90),
    ((SELECT max(id) FROM pedidos), 'COCA',   2,  6.50);

-- Bruno: 1x X-Salada + 1x Guaraná = 31,90
INSERT INTO pedidos (cliente_id, total) VALUES
    ((SELECT id FROM clientes WHERE email = 'bruno@email.com'), 31.90);
INSERT INTO itens_pedido (pedido_id, produto_codigo, quantidade, preco_unitario) VALUES
    ((SELECT max(id) FROM pedidos), 'XSALADA', 1, 25.90),
    ((SELECT max(id) FROM pedidos), 'GUARANA', 1,  6.00);
