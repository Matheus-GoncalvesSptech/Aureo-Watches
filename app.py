import os
import re
import secrets
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv
from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   render_template_string, send_from_directory, session, url_for)
from mysql.connector import IntegrityError, errorcode
from werkzeug.security import check_password_hash, generate_password_hash

if os.getenv("LOCALAPPDATA"):
    load_dotenv(Path(os.environ["LOCALAPPDATA"]) / "AureoWatches" / ".env",
                interpolate=False)

app = Flask(__name__, static_folder=None)
app.config.update(
    SECRET_KEY=os.environ["AUREO_SECRET_KEY"],
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("AUREO_HTTPS") == "1",
    MAX_CONTENT_LENGTH=64 * 1024,
)


def banco():
    if "db" not in g:
        g.db = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.environ["MYSQL_USER"],
            password=os.environ["MYSQL_PASSWORD"],
            database="aureo_watches",
            charset="utf8mb4",
        )
    return g.db


@app.teardown_appcontext
def fechar_banco(erro):
    if "db" in g:
        g.db.close()


@app.before_request
def validar_formulario():
    if request.method == "POST":
        token = session.get("csrf")
        recebido = request.form.get("csrf", "")
        if not token or not secrets.compare_digest(token.encode(), recebido.encode()):
            abort(400, "Formulário expirado. Recarregue a página e tente novamente.")


def formulario(tela, erro=None, status=200):
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return render_template("atendimento.html", tela=tela, erro=erro), status


@app.get("/")
@app.get("/index.html")
def inicio():
    pagina = Path(app.root_path, "index.html").read_text(encoding="utf-8")
    return render_template_string(pagina), {"Cache-Control": "private, no-store"}


@app.get("/<pasta>/<path:arquivo>")
def recurso(pasta, arquivo):
    if pasta not in {"css", "img", "js"}:
        abort(404)
    return send_from_directory(os.path.join(app.root_path, pasta), arquivo)


@app.route("/login", methods=["GET", "POST"])
@app.route("/cadastro", methods=["GET", "POST"])
def conta():
    cadastro = request.path == "/cadastro"
    tela = "cadastro" if cadastro else "login"
    if "usuario_id" in session:
        return redirect(url_for("contato"))
    if request.method == "GET":
        return formulario(tela)

    email = request.form.get("email", "").strip().lower()
    senha = request.form.get("senha", "")
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return formulario(tela, "Informe um e-mail válido.", 400)
    if not senha or len(senha) > 128 or (cadastro and len(senha) < 8):
        return formulario(tela, "Use uma senha de 8 a 128 caracteres." if cadastro
                          else "E-mail ou senha incorretos.", 400)

    db = banco()
    with db.cursor() as cursor:
        if cadastro:
            try:
                cursor.execute("INSERT INTO usuarios (email, senha_hash) VALUES (%s, %s)",
                               (email, generate_password_hash(senha)))
                usuario_id = cursor.lastrowid
                db.commit()
            except IntegrityError as erro:
                if erro.errno != errorcode.ER_DUP_ENTRY:
                    raise
                return formulario(tela, "Este e-mail já tem uma conta. Acesse pelo login.", 409)
        else:
            cursor.execute("SELECT id, senha_hash FROM usuarios WHERE email = %s", (email,))
            usuario = cursor.fetchone()
            if not usuario or not check_password_hash(usuario[1], senha):
                return formulario(tela, "E-mail ou senha incorretos.", 401)
            usuario_id = usuario[0]
    session.clear()
    session["usuario_id"] = usuario_id
    return redirect(url_for("contato"), code=303)


@app.route("/contato", methods=["GET", "POST"])
def contato():
    if "usuario_id" not in session:
        return redirect("/login", code=303)
    if request.method == "POST":
        mensagem = request.form.get("mensagem", "").strip()
        if not 1 <= len(mensagem) <= 4000:
            return formulario("contato", "Escreva uma mensagem de até 4.000 caracteres.", 400)
        db = banco()
        with db.cursor() as cursor:
            cursor.execute("INSERT INTO mensagens_contato (usuario_id, mensagem) VALUES (%s, %s)",
                           (session["usuario_id"], mensagem))
        db.commit()
        flash("Sua mensagem foi registrada.")
        return redirect(url_for("contato"), code=303)
    return formulario("contato")


@app.post("/sair")
def sair():
    session.clear()
    return redirect(url_for("inicio"), code=303)
