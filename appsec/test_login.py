"""Demonstracao de SQL injection local: vulneravel versus corrigido.

Todos os casos usam SQLite temporario e contas ficticias. Nunca use a funcao
vulneravel fora deste laboratorio.
"""

import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app_securizado import hash_senha, fazer_login as login_seguro

TEMP_DB_DIR = tempfile.TemporaryDirectory(prefix="dio-login-lab-")
DB_VULNERAVEL = os.path.join(TEMP_DB_DIR.name, "teste_vulneravel.db")
DB_SEGURO = os.path.join(TEMP_DB_DIR.name, "teste_seguro.db")


def fazer_login_vulneravel(usuario, senha, caminho_bd=DB_VULNERAVEL):
    conexao = sqlite3.connect(caminho_bd)
    try:
        query = f"SELECT * FROM usuarios WHERE username = '{usuario}' AND password = '{senha}'"
        resultado = conexao.execute(query).fetchone()
    finally:
        conexao.close()
    return "acesso permitido" if resultado else "acesso negado"


def preparar_banco(caminho, senhas_em_hash):
    if os.path.exists(caminho):
        os.remove(caminho)
    conexao = sqlite3.connect(caminho)
    try:
        conexao.execute(
            "CREATE TABLE usuarios ("
            "id INTEGER PRIMARY KEY, "
            "username TEXT UNIQUE NOT NULL, "
            "password TEXT NOT NULL)"
        )
        usuarios = [("admin", "Admin@123"), ("ana", "S3nhaforte123")]
        conexao.executemany(
            "INSERT INTO usuarios (username, password) VALUES (?, ?)",
            [(u, hash_senha(p) if senhas_em_hash else p) for u, p in usuarios],
        )
        conexao.commit()
    finally:
        conexao.close()


CENARIOS = [
    ("Credenciais corretas", "admin", "Admin@123"),
    ("Senha incorreta", "admin", "senha-errada"),
    ("Usuario inexistente", "ninguem", "qualquer"),
    ("Injecao booleana", "' OR '1'='1' --", "qualquer"),
    ("Comentario SQL", "admin' --", "qualquer"),
    ("Injecao na senha", "admin", "' OR '1'='1"),
]


def main():
    preparar_banco(DB_VULNERAVEL, senhas_em_hash=False)
    preparar_banco(DB_SEGURO, senhas_em_hash=True)

    print(f"{'CENARIO':<28} {'VULNERAVEL':<18} {'CORRIGIDO':<18}")
    print("-" * 66)
    for nome, usuario, senha in CENARIOS:
        vulneravel = fazer_login_vulneravel(usuario, senha, DB_VULNERAVEL)
        seguro = login_seguro(usuario, senha, DB_SEGURO)
        print(f"{nome:<28} {vulneravel:<18} {seguro:<18}")

    assert fazer_login_vulneravel("' OR '1'='1' --", "qualquer", DB_VULNERAVEL) == "acesso permitido"
    assert login_seguro("' OR '1'='1' --", "qualquer", DB_SEGURO) == "acesso negado"
    assert login_seguro("admin", "Admin@123", DB_SEGURO) == "acesso permitido"
    print("\nDemonstracao concluida somente nos bancos SQLite temporarios.")


if __name__ == "__main__":
    main()
