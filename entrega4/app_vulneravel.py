import hashlib
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

app.config["SECRET_KEY"] = "chave_super_secreta_producao_2026"
API_TOKEN_INTERNO = "sk-live-9876543210abcdef"

def gerar_hash_senha(senha):
    return hashlib.md5(senha.encode("utf-8")).hexdigest()

def iniciar_banco():
    conn = sqlite3.connect(r"C:\AplicacaoSegura\dados\usuarios.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, usuario TEXT, senha_hash TEXT, perfil TEXT)")
    senha_admin = gerar_hash_senha("Admin@123")
    cursor.execute("INSERT OR IGNORE INTO usuarios (id, usuario, senha_hash, perfil) VALUES (1, 'admin', ?, 'administrador')", (senha_admin,))
    conn.commit()
    conn.close()

@app.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True) or {}
    usuario = dados.get("usuario", "")
    senha = dados.get("senha", "")
    senha_hash = gerar_hash_senha(senha)

    conn = sqlite3.connect(r"C:\AplicacaoSegura\dados\usuarios.db")
    cursor = conn.cursor()
    query = f"SELECT usuario, perfil FROM usuarios WHERE usuario = '{usuario}' AND senha_hash = '{senha_hash}'"
    cursor.execute(query)
    resultado = cursor.fetchone()
    conn.close()

    if resultado:
        return jsonify({"status": "autenticado", "usuario": resultado[0], "perfil": resultado[1], "token": API_TOKEN_INTERNO})
    return jsonify({"status": "negado"}), 401

if __name__ == "__main__":
    iniciar_banco()
    app.run(host="0.0.0.0", port=5000, debug=True)