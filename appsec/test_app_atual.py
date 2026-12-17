"""Regressao local da implementacao segura em agent/app.py.

Usa apenas SQLite temporario e contas sinteticas; nao inicia servidor nem acessa a rede.
"""

import importlib.util
import os
import sqlite3
import sys
import tempfile

AGENT = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "agent", "app.py")
)
TEMP_DB_DIR = tempfile.TemporaryDirectory(prefix="dio-agent-appsec-")
DB = os.path.join(TEMP_DB_DIR.name, "teste_app_atual.db")


def carregar_modulo(caminho):
    spec = importlib.util.spec_from_file_location("app_atual", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


app = carregar_modulo(AGENT)


def preparar_banco(caminho, hash_senhas=True):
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
        usuarios = [
            ("admin", "Admin@123"),
            ("o'brien", "Senha123!"),
            ("ana", "S3nhaforte123"),
        ]
        conexao.executemany(
            "INSERT INTO usuarios (username, password) VALUES (?, ?)",
            [(u, app.hash_senha(p) if hash_senhas else p) for u, p in usuarios],
        )
        conexao.commit()
    finally:
        conexao.close()


CENARIOS = [
    ("Credenciais admin", "admin", "Admin@123", "acesso permitido"),
    ("Usuario com apostrofo", "o'brien", "Senha123!", "acesso permitido"),
    ("Credenciais ana", "ana", "S3nhaforte123", "acesso permitido"),
    ("Senha incorreta", "admin", "senha-errada", "acesso negado"),
    ("Usuario inexistente", "ninguem", "qualquer", "acesso negado"),
    ("Senha vazia", "admin", "", "acesso negado"),
    ("Usuario vazio", "", "Admin@123", "acesso negado"),
    ("Injecao booleana no usuario", "' OR '1'='1' --", "qualquer", "acesso negado"),
    ("Comentario no usuario", "admin' --", "qualquer", "acesso negado"),
    ("Injecao booleana na senha", "admin", "' OR '1'='1", "acesso negado"),
    ("Injecao UNION", "x' UNION SELECT 1,'admin','x' --", "qualquer", "acesso negado"),
    ("Aspas literal no usuario", "admin'", "Admin@123", "acesso negado"),
    ("Espaco no usuario", " admin", "Admin@123", "acesso negado"),
    ("Usuario None", None, "Admin@123", "acesso negado"),
    ("Senha numerica", "admin", 123, "acesso negado"),
    ("Usuario lista", ["admin"], "Admin@123", "acesso negado"),
    ("Usuario acima do limite", "a" * 151, "Admin@123", "acesso negado"),
    ("Senha acima do limite", "admin", "a" * 2000, "acesso negado"),
]


def main():
    falhas = 0
    preparar_banco(DB, hash_senhas=True)

    print("=== CENARIOS COM BANCO LOCAL E HASHES ===")
    for nome, usuario, senha, esperado in CENARIOS:
        obtido = app.fazer_login(usuario, senha, DB)
        ok = obtido == esperado
        falhas += 0 if ok else 1
        print(f"{nome:<34} {obtido:<16} {'OK' if ok else 'FALHOU'}")

    print("\n=== VERIFICACOES DE HASH ===")
    h1 = app.hash_senha("mesma-senha")
    h2 = app.hash_senha("mesma-senha")
    verificacoes = [
        ("Salt aleatorio", h1 != h2),
        ("Senha correta", app.verificar_senha("mesma-senha", h1)),
        ("Senha errada", not app.verificar_senha("outra", h1)),
        ("Hash malformado", not app.verificar_senha("x", "hash-invalido")),
        ("Iteracoes limitadas", not app.verificar_senha("x", "pbkdf2_sha256$999999999$00$00")),
        ("Texto puro rejeitado", not app.verificar_senha("Admin@123", "Admin@123")),
    ]
    for nome, ok in verificacoes:
        falhas += 0 if ok else 1
        print(f"{nome:<34} {'OK' if ok else 'FALHOU'}")

    print("\n=== BANCO LEGADO EM TEXTO PURO ===")
    preparar_banco(DB, hash_senhas=False)
    obtido = app.fazer_login("admin", "Admin@123", DB)
    ok = obtido == "acesso negado"
    falhas += 0 if ok else 1
    print(f"Migracao de hash necessaria: {obtido} {'OK' if ok else 'FALHOU'}")

    print("\n=== CHECAGEM ESTATICA DA FONTE ===")
    with open(AGENT, encoding="utf-8") as arquivo:
        fonte = arquivo.read()
    problemas = []
    if "execute(f" in fonte or "execute( f" in fonte:
        problemas.append("SQL interpolado com f-string")
    if "username = '" in fonte.replace("username = ?", ""):
        problemas.append("SQL usa aspas ao concatenar username")
    if problemas:
        falhas += len(problemas)
        print("FALHOU: " + ", ".join(problemas))
    else:
        print("SQL parametrizado; nenhuma interpolacao encontrada.")

    print("\n" + ("TODOS OS TESTES PASSARAM" if falhas == 0 else f"{falhas} FALHA(S)"))
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
