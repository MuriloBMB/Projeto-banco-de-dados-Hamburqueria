import os

from utilitarios.senha import conferir, gerar_hash

CAMPOS_CADASTRO = ["nome", "telefone", "endereco", "email", "senha"]


def entrar(con, email, senha):
    email = email.strip().lower()

    # O admin não fica no banco: o login dele está no .env.
    admin_senha = os.getenv("ADMIN_SENHA", "")
    if admin_senha and email == os.getenv("ADMIN_EMAIL", "").lower() and senha == admin_senha:
        return {"papel": "admin", "id": None, "nome": "Administrador"}

    cliente = con.execute("SELECT id, nome, senha FROM clientes WHERE email = %s", (email,)).fetchone()
    if cliente is None or not conferir(senha, cliente[2]):
        raise ValueError("Email ou senha incorretos.")
    return {"papel": "cliente", "id": cliente[0], "nome": cliente[1]}


def cadastrar(con, form):
    dados = {campo: form.get(campo, "").strip() for campo in CAMPOS_CADASTRO}
    dados["email"] = dados["email"].lower()

    if "" in dados.values():
        raise ValueError("Preencha todos os campos.")
    if len(dados["senha"]) < 6:
        raise ValueError("A senha precisa ter pelo menos 6 caracteres.")
    if con.execute("SELECT 1 FROM clientes WHERE email = %s", (dados["email"],)).fetchone():
        raise ValueError("Já existe uma conta com esse email.")

    cliente_id = con.execute(
        "INSERT INTO clientes (nome, telefone, endereco, email, senha) VALUES (%s, %s, %s, %s, %s) RETURNING id",
        (dados["nome"], dados["telefone"], dados["endereco"], dados["email"], gerar_hash(dados["senha"])),
    ).fetchone()[0]
    return {"papel": "cliente", "id": cliente_id, "nome": dados["nome"]}
