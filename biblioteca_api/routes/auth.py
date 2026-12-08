# Autor: Ian Guilherme Oliveira Clauhs
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db

auth_bp = Blueprint("auth", __name__)

PERFIS_VALIDOS = ("usuario", "administrador")


def gerar_token(usuario):
    payload = {
        "sub": str(usuario["id"]),
        "perfil": usuario["perfil"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=2),
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def token_obrigatorio(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        cabecalho = request.headers.get("Authorization", "")
        if not cabecalho.startswith("Bearer "):
            return jsonify({"erro": "Token não informado"}), 401
        token = cabecalho.split(" ", 1)[1]
        try:
            dados = jwt.decode(
                token, current_app.config["SECRET_KEY"], algorithms=["HS256"]
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"erro": "Token expirado"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"erro": "Token inválido"}), 401
        g.usuario_id = int(dados["sub"])
        g.perfil = dados["perfil"]
        return f(*args, **kwargs)

    return decorada


def administrador_obrigatorio(f):
    @wraps(f)
    @token_obrigatorio
    def decorada(*args, **kwargs):
        if g.perfil != "administrador":
            return jsonify({"erro": "Acesso negado: apenas administradores"}), 403
        return f(*args, **kwargs)

    return decorada


@auth_bp.route("/cadastro", methods=["POST"])
def cadastro():
    dados = request.get_json(silent=True) or {}
    nome = (dados.get("nome") or "").strip()
    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha") or ""
    perfil = dados.get("perfil", "usuario")

    if not nome or not email or not senha:
        return jsonify({"erro": "Campos obrigatórios: nome, email, senha"}), 400
    if perfil not in PERFIS_VALIDOS:
        return jsonify({"erro": "Perfil deve ser 'usuario' ou 'administrador'"}), 400

    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), perfil),
        )
        conn.commit()
        novo_id = cur.lastrowid
    except sqlite3.IntegrityError:
        return jsonify({"erro": "E-mail já cadastrado"}), 409
    finally:
        conn.close()

    return (
        jsonify(
            {
                "mensagem": "Usuário cadastrado com sucesso",
                "usuario": {"id": novo_id, "nome": nome, "email": email, "perfil": perfil},
            }
        ),
        201,
    )


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True) or {}
    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha") or ""

    if not email or not senha:
        return jsonify({"erro": "Campos obrigatórios: email, senha"}), 400

    conn = get_db()
    usuario = conn.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    conn.close()

    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "E-mail ou senha inválidos"}), 401

    return jsonify({"mensagem": "Login realizado com sucesso", "token": gerar_token(usuario)}), 200


@auth_bp.route("/perfil", methods=["GET"])
@token_obrigatorio
def perfil():
    conn = get_db()
    usuario = conn.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?", (g.usuario_id,)
    ).fetchone()
    conn.close()

    if usuario is None:
        return jsonify({"erro": "Usuário não encontrado"}), 404
    return jsonify(dict(usuario)), 200
