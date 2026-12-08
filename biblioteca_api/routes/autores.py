# Autor: Ian Guilherme Oliveira Clauhs
from flask import Blueprint, jsonify, request

from database import get_db

autores_bp = Blueprint("autores", __name__, url_prefix="/autores")


def buscar_autor(conn, autor_id):
    return conn.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()


@autores_bp.route("", methods=["GET"])
def listar_autores():
    conn = get_db()
    autores = conn.execute("SELECT * FROM autores ORDER BY id").fetchall()
    conn.close()
    return jsonify([dict(a) for a in autores]), 200


@autores_bp.route("/<int:autor_id>", methods=["GET"])
def consultar_autor(autor_id):
    conn = get_db()
    autor = buscar_autor(conn, autor_id)
    conn.close()
    if autor is None:
        return jsonify({"erro": "Autor não encontrado"}), 404
    return jsonify(dict(autor)), 200


@autores_bp.route("", methods=["POST"])
def cadastrar_autor():
    dados = request.get_json(silent=True) or {}
    nome = (dados.get("nome") or "").strip()
    nacionalidade = dados.get("nacionalidade")

    if not nome:
        return jsonify({"erro": "O campo 'nome' é obrigatório"}), 400

    conn = get_db()
    cur = conn.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)", (nome, nacionalidade)
    )
    conn.commit()
    autor = buscar_autor(conn, cur.lastrowid)
    conn.close()
    return jsonify(dict(autor)), 201


@autores_bp.route("/<int:autor_id>", methods=["PUT"])
def atualizar_autor(autor_id):
    dados = request.get_json(silent=True) or {}
    nome = (dados.get("nome") or "").strip()
    nacionalidade = dados.get("nacionalidade")

    if not nome:
        return jsonify({"erro": "O campo 'nome' é obrigatório"}), 400

    conn = get_db()
    if buscar_autor(conn, autor_id) is None:
        conn.close()
        return jsonify({"erro": "Autor não encontrado"}), 404

    conn.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (nome, nacionalidade, autor_id),
    )
    conn.commit()
    autor = buscar_autor(conn, autor_id)
    conn.close()
    return jsonify(dict(autor)), 200


@autores_bp.route("/<int:autor_id>", methods=["DELETE"])
def excluir_autor(autor_id):
    conn = get_db()
    if buscar_autor(conn, autor_id) is None:
        conn.close()
        return jsonify({"erro": "Autor não encontrado"}), 404

    possui_livros = conn.execute(
        "SELECT 1 FROM livros WHERE autor_id = ? LIMIT 1", (autor_id,)
    ).fetchone()
    if possui_livros:
        conn.close()
        return jsonify({"erro": "Não é possível excluir: autor possui livros cadastrados"}), 409

    conn.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Autor excluído com sucesso"}), 200
