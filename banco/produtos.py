def listar(con, busca=""):
    return con.execute(
        "SELECT codigo, nome, descricao, preco FROM produtos "
        "WHERE (codigo || ' ' || nome || ' ' || descricao) ILIKE %s ORDER BY nome",
        ("%" + busca + "%",),
    ).fetchall()


def buscar(con, codigo):
    return con.execute(
        "SELECT codigo, nome, descricao, preco FROM produtos WHERE codigo = %s", (codigo,)
    ).fetchone()


def salvar(con, form):
    valores = (form.get("nome", ""), form.get("descricao", ""), form.get("preco", ""), form.get("codigo", ""))
    if "editando" in form:
        con.execute("UPDATE produtos SET nome = %s, descricao = %s, preco = %s WHERE codigo = %s", valores)
    else:
        con.execute("INSERT INTO produtos (nome, descricao, preco, codigo) VALUES (%s, %s, %s, %s)", valores)


def excluir(con, codigo):
    con.execute("DELETE FROM produtos WHERE codigo = %s", (codigo,))
