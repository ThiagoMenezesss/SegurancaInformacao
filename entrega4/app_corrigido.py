import hmac
import os
import sqlite3
from pathlib import Path
from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

SECRET_KEY = os.environ.get("APP_SECRET_KEY")
if not SECRET_KEY or len(SECRET_KEY) < 32:
    raise RuntimeError("Variavel de ambiente APP_SECRET_KEY ausente ou com menos de 32 caracteres.")
app.config["SECRET_KEY"] = SECRET_KEY

BASE_DIR = Path(os.environ.get("APP_DATA_DIR", r"C:\AplicacaoSegura\dados"))
DB_PATH = BASE_DIR / "usuarios.db"

def gerar_hash_senha(senha):
    return generate_password_hash(senha, method="pbkdf2:sha256:600000")

def iniciar_banco():
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, usuario TEXT UNIQUE, senha_hash TEXT, perfil TEXT)")
    senha_inicial = os.environ.get("ADMIN_INIT_PASSWORD")
    if senha_inicial:
        cursor.execute(
            "INSERT OR IGNORE INTO usuarios (id, usuario, senha_hash, perfil) VALUES (1, 'admin', ?, 'administrador')",
            (gerar_hash_senha(senha_inicial),),
        )
    conn.commit()
    conn.close()

@app.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True) or {}
    usuario = str(dados.get("usuario", "")).strip()
    senha = str(dados.get("senha", ""))

    if not usuario or not senha:
        return jsonify({"status": "credenciais_invalidas"}), 400

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT usuario, senha_hash, perfil FROM usuarios WHERE usuario = ?", (usuario,))
    registro = cursor.fetchone()
    conn.close()

    if registro and check_password_hash(registro[1], senha):
        return jsonify({"status": "autenticado", "usuario": registro[0], "perfil": registro[2]})

    hmac.compare_digest("dummy_hash", "dummy_input")
    return jsonify({"status": "negado"}), 401

if __name__ == "__main__":
    iniciar_banco()
    app.run(host="127.0.0.1", port=5000, debug=False)