def listar(con, busca=""):
    # Uma linha por pedido; string_agg junta os itens do pedido num texto só (um por linha).
    return con.execute(
        """
        SELECT p.id, p.data, c.nome, c.telefone, c.endereco,
               string_agg(i.quantidade || '× ' || pr.nome, E'\\n' ORDER BY pr.nome), p.total
        FROM pedidos p
        JOIN clientes c ON c.id = p.cliente_id
        JOIN itens_pedido i ON i.pedido_id = p.id
        JOIN produtos pr ON pr.codigo = i.produto_codigo
        GROUP BY p.id, c.id
        HAVING p.id::text = %s OR c.nome ILIKE %s OR string_agg(pr.nome, ' ') ILIKE %s
        ORDER BY p.id DESC
        """,
        (busca.lstrip("#"), "%" + busca + "%", "%" + busca + "%"),
    ).fetchall()


def registrar(con, cliente_id, codigos, quantidades):
    if len(codigos) == 0:
        raise ValueError("Adicione pelo menos um item do cardápio.")
    if len(codigos) != len(quantidades):
        raise ValueError("Informe a quantidade de cada item.")

    pedido_id = con.execute(
        "INSERT INTO pedidos (cliente_id, total) VALUES (%s, 0) RETURNING id", (cliente_id,)
    ).fetchone()[0]

    for codigo, quantidade in zip(codigos, quantidades):
        if not quantidade.isdigit() or int(quantidade) < 1:
            raise ValueError("Quantidade inválida.")
        # O preço vem do banco (não do navegador) e fica guardado no item:
        # se o cardápio mudar depois, o pedido antigo não muda.
        item = con.execute(
            "INSERT INTO itens_pedido (pedido_id, produto_codigo, quantidade, preco_unitario) "
            "SELECT %s, codigo, %s, preco FROM produtos WHERE codigo = %s",
            (pedido_id, int(quantidade), codigo),
        )
        if item.rowcount == 0:
            raise ValueError("Item " + codigo + " não está no cardápio.")

    con.execute(
        "UPDATE pedidos SET total = (SELECT sum(quantidade * preco_unitario) FROM itens_pedido "
        "WHERE pedido_id = %s) WHERE id = %s",
        (pedido_id, pedido_id),
    )
    return pedido_id
