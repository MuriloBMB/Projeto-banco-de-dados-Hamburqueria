import hashlib
import hmac
import secrets

# A senha é guardada como "sal$hash". O sal é aleatório: senhas iguais geram hashes diferentes.


def calcular(senha, sal):
    return hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(sal), 100_000).hex()


def gerar_hash(senha):
    sal = secrets.token_hex(16)
    return sal + "$" + calcular(senha, sal)


def conferir(senha, guardado):
    sal, resumo = guardado.split("$")
    return hmac.compare_digest(calcular(senha, sal), resumo)
