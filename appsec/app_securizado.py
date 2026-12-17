"""Implementação segura usada pela demonstração local de autenticação.

O teste test_login.py compara esta função com uma versão vulnerável isolada
e usa apenas bancos SQLite temporários e contas sintéticas.
"""

import hashlib
import hmac
import os
import sqlite3

PBKDF2_ALGORITMO = "sha256"
PBKDF2_ITERACOES = 600_000
SALT_BYTES = 16
TAMANHO_MAX_USUARIO = 150
TAMANHO_MAX_SENHA = 1024


def hash_senha(senha: str, salt: bytes | None = None) -> str:
    """Gera 'pbkdf2_sha256$iteracoes$salt_hex$hash_hex'."""
    if not isinstance(senha, str):
        raise TypeError("senha deve ser uma string")
    salt = salt or os.urandom(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        PBKDF2_ALGORITMO, senha.encode("utf-8"), salt, PBKDF2_ITERACOES
    )
    return f"pbkdf2_sha256${PBKDF2_ITERACOES}${salt.hex()}${digest.hex()}"


def verificar_senha(senha: str, armazenada: str) -> bool:
    """Compara a senha com o hash salvo em tempo constante."""
    try:
        algoritmo, iteracoes, salt_hex, digest_hex = armazenada.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        iteracoes = int(iteracoes)
        # Limite para que um banco comprometido nao possa usar iteracoes absurdas.
        if not 100_000 <= iteracoes <= 2_000_000:
            return False
        digest = hashlib.pbkdf2_hmac(
            PBKDF2_ALGORITMO,
            senha.encode("utf-8"),
            bytes.fromhex(salt_hex),
            iteracoes,
        )
    except (ValueError, AttributeError, TypeError):
        return False
    return hmac.compare_digest(digest.hex(), digest_hex)


# Hash fictício: faz o caminho "usuário inexistente" custar o mesmo tempo
# que o caminho "senha errada", evitando enumeração de usuários por tempo.
_HASH_USUARIO_INEXISTENTE = hash_senha("valor-aleatorio-nao-utilizavel")


def fazer_login(usuario: str, senha: str, caminho_bd: str = "banco_de_dados.db") -> str:
    if not isinstance(usuario, str) or not isinstance(senha, str):
        return "acesso negado"
    if (
        not usuario
        or len(usuario) > TAMANHO_MAX_USUARIO
        or len(senha) > TAMANHO_MAX_SENHA
    ):
        return "acesso negado"

    conexao = None
    try:
        conexao = sqlite3.connect(caminho_bd)
        cursor = conexao.cursor()
        # '?' é marcador de parâmetro: os valores nunca entram no texto do SQL.
        cursor.execute("SELECT password FROM usuarios WHERE username = ?", (usuario,))
        linha = cursor.fetchone()
    except sqlite3.Error:
        # Falha genérica: não revela detalhes do banco ao atacante.
        return "acesso negado"
    finally:
        if conexao is not None:
            conexao.close()

    if linha is None:
        verificar_senha(senha, _HASH_USUARIO_INEXISTENTE)
        return "acesso negado"

    if verificar_senha(senha, linha[0]):
        return "acesso permitido"
    return "acesso negado"
