# Servidor da hamburgueria. O Flask recebe cada requisição do navegador, chama as funções de
# banco/ (onde fica todo o SQL) e devolve uma tela HTML de templates/.
#   python app.py               abre o site em http://127.0.0.1:8000
#   python app.py --inicializar cria as tabelas no PostgreSQL
import os
import secrets
import sys

sys.dont_write_bytecode = True

from functools import wraps

import psycopg
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for

from banco import contas, pedidos, produtos
from banco.conexao import conectar, criar_tabelas
from utilitarios.formato import dinheiro

load_dotenv()
PORTA = 8000

app = Flask(__name__)

# O Flask guarda quem está logado num cookie assinado com a FLASK_SECRET_KEY do .env.
# Sem a chave, ninguém consegue alterar o cookie para se passar por outro usuário ou pelo admin.
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.add_template_filter(dinheiro)


def usuario_logado():
    return session.get("usuario")


# Deixa a variável "usuario" disponível em todas as páginas (o nome aparece no cabeçalho).
@app.context_processor
def dados_das_paginas():
    return {"usuario": usuario_logado()}


# ---------- Controle de acesso ----------
# Cada perfil tem a sua página inicial (cliente: cardápio; admin: histórico de pedidos).
# O decorador @exige protege as rotas: quem não está logado com o perfil certo volta para a
# página inicial dele, então o cliente nunca abre as telas do admin, e o contrário também.

def inicio():
    usuario = usuario_logado()
    if usuario is None:
        return url_for("login")
    if usuario["papel"] == "admin":
        return url_for("pedidos_pagina")
    return url_for("cardapio")


def exige(papel):
    def decorador(rota):
        @wraps(rota)
        def protegida(*args, **kwargs):
            usuario = usuario_logado()
            if usuario is None or usuario["papel"] != papel:
                return redirect(inicio())
            return rota(*args, **kwargs)

        return protegida

    return decorador


# ---------- Erros ----------
# Os erros do banco (ex.: a FK impedindo excluir um produto que já foi vendido) e as validações
# do Python (ValueError) viram um aviso vermelho na tela, em vez de derrubar o site.

def mensagem_de_erro(e):
    if isinstance(e, psycopg.Error):
        return e.diag.message_primary or "Não foi possível acessar o banco de dados."
    return str(e)


@app.errorhandler(psycopg.Error)
def erro_do_banco(e):
    flash(mensagem_de_erro(e), "erro")
    return render_template("erro.html")


@app.errorhandler(404)
def nao_encontrada(e):
    return redirect(inicio())


@app.get("/")
def raiz():
    return redirect(inicio())


# ---------- Rotas ----------
# GET mostra uma tela; POST recebe um formulário. Todo POST grava dentro de "with conectar()"
# (COMMIT se der certo, ROLLBACK se der erro), mostra um aviso com flash() e redireciona para
# uma tela GET, assim atualizar a página não envia o formulário de novo.

# Login: entrar, criar conta e sair.

@app.get("/login")
def login():
    if usuario_logado():
        return redirect(inicio())
    return render_template("login.html")


@app.post("/login")
def entrar():
    return abrir_sessao(lambda con: contas.entrar(con, request.form.get("email", ""), request.form.get("senha", "")))


@app.post("/cadastro")
def cadastro():
    return abrir_sessao(lambda con: contas.cadastrar(con, request.form))


def abrir_sessao(buscar_usuario):
    try:
        with conectar() as con:
            usuario = buscar_usuario(con)
    except (ValueError, psycopg.Error) as e:
        flash(mensagem_de_erro(e), "erro")
        return redirect(url_for("login"))
    session.clear()
    session["usuario"] = usuario
    return redirect(inicio())


@app.post("/sair")
def sair():
    session.clear()
    return redirect(url_for("login"))


# Cliente: ver o cardápio e finalizar a compra (o pedido fica no nome de quem está logado).

@app.get("/cardapio")
@exige("cliente")
def cardapio():
    with conectar() as con:
        itens = produtos.listar(con)
    return render_template("cardapio.html", itens=itens)


@app.post("/cardapio")
@exige("cliente")
def finalizar_compra():
    try:
        with conectar() as con:
            numero = pedidos.registrar(
                con, usuario_logado()["id"], request.form.getlist("produto"), request.form.getlist("quantidade")
            )
        flash(f"Pedido #{numero} registrado! Obrigado.", "ok")
    except (ValueError, psycopg.Error) as e:
        flash(mensagem_de_erro(e), "erro")
    return redirect(url_for("cardapio"))


# Admin: histórico de pedidos e cadastro dos itens do cardápio (novo, editar, excluir, buscar).

@app.get("/pedidos")
@exige("admin")
def pedidos_pagina():
    busca = request.args.get("busca", "")
    with conectar() as con:
        lista = pedidos.listar(con, busca)
    return render_template("pedidos.html", pedidos=lista, busca=busca)


@app.get("/produtos")
@exige("admin")
def produtos_pagina():
    busca = request.args.get("busca", "")
    editar = request.args.get("editar", "")
    with conectar() as con:
        produto = produtos.buscar(con, editar) if editar else None
        lista = produtos.listar(con, busca)
    return render_template("produtos.html", produto=produto, produtos=lista, busca=busca)


@app.post("/produtos")
@exige("admin")
def salvar_produto():
    try:
        with conectar() as con:
            produtos.salvar(con, request.form)
        flash("Item salvo.", "ok")
    except (ValueError, psycopg.Error) as e:
        flash(mensagem_de_erro(e), "erro")
    return redirect(url_for("produtos_pagina"))


@app.post("/produtos/excluir")
@exige("admin")
def excluir_produto():
    try:
        with conectar() as con:
            produtos.excluir(con, request.form.get("codigo", ""))
        flash("Item excluído.", "ok")
    except (ValueError, psycopg.Error) as e:
        flash(mensagem_de_erro(e), "erro")
    return redirect(url_for("produtos_pagina"))


if __name__ == "__main__":
    if "--inicializar" in sys.argv:
        criar_tabelas()
        print("Banco inicializado.")
    else:
        print(f"Hamburgueria: http://127.0.0.1:{PORTA}")
        app.run(host="127.0.0.1", port=PORTA)
