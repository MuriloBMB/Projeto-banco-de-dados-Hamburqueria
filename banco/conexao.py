from pathlib import Path

import psycopg
from dotenv import load_dotenv

# O psycopg conecta usando as variáveis do .env (PGHOST, PGUSER, PGPASSWORD...).
load_dotenv()


def conectar():
    # Usado com "with": se tudo der certo faz COMMIT; se der erro, ROLLBACK.
    return psycopg.connect()


def criar_tabelas():
    sql = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    with conectar() as con:
        con.execute(sql)
