# Autor: Ian Guilherme Oliveira Clauhs
from flask import Blueprint, jsonify, request

from database import get_db
from routes.auth import administrador_obrigatorio

livros_bp = Blueprint("livros", __name__, url_prefix="/livros")

SELECT_LIVROS = """
    SELECT l.id, l.titulo, l.ano, l.autor_id,
           a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
    FROM livros l
    JOIN autores a ON a.id = l.autor_id
"""


def formatar_livro(linha):
    return {
        "id": linha["id"],
        "titulo": linha["titulo"],
        "ano": linha["ano"],
        "autor": {
            "id": linha["autor_id"],
            "nome": linha["autor_nome"],
            "nacionalidade": linha["autor_nacionalidade"],
        },
    }


def buscar_livro(conn, livro_id):
    return conn.execute(SELECT_LIVROS + " WHERE l.id = ?", (livro_id,)).fetchone()


def validar_livro(dados):
    """Retorna (titulo, ano, autor_id, mensagem_de_erro)."""
    titulo = (dados.get("titulo") or "").strip()
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    if not titulo or autor_id is None:
        return None, None, None, "Campos obrigatórios: titulo, autor_id"
    if not isinstance(autor_id, int) or isinstance(autor_id, bool):
        return None, None, None, "'autor_id' deve ser um número inteiro"
    if ano is not None and (not isinstance(ano, int) or isinstance(ano, bool)):
        return None, None, None, "'ano' deve ser um número inteiro"
    return titulo, ano, autor_id, None


@livros_bp.route("", methods=["GET"])
def listar_livros():
    conn = get_db()
    livros = conn.execute(SELECT_LIVROS + " ORDER BY l.id").fetchall()
    conn.close()
    return jsonify([formatar_livro(l) for l in livros]), 200


@livros_bp.route("/<int:livro_id>", methods=["GET"])
def consultar_livro(livro_id):
    conn = get_db()
    livro = buscar_livro(conn, livro_id)
    conn.close()
    if livro is None:
        return jsonify({"erro": "Livro não encontrado"}), 404
    return jsonify(formatar_livro(livro)), 200


@livros_bp.route("", methods=["POST"])
@administrador_obrigatorio
def cadastrar_livro():
    titulo, ano, autor_id, erro = validar_livro(request.get_json(silent=True) or {})
    if erro:
        return jsonify({"erro": erro}), 400

    conn = get_db()
    if conn.execute("SELECT 1 FROM autores WHERE id = ?", (autor_id,)).fetchone() is None:
        conn.close()
        return jsonify({"erro": "Autor informado não existe"}), 404

    cur = conn.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (titulo, ano, autor_id),
    )
    conn.commit()
    livro = buscar_livro(conn, cur.lastrowid)
    conn.close()
    return jsonify(formatar_livro(livro)), 201


@livros_bp.route("/<int:livro_id>", methods=["PUT"])
@administrador_obrigatorio
def atualizar_livro(livro_id):
    titulo, ano, autor_id, erro = validar_livro(request.get_json(silent=True) or {})
    if erro:
        return jsonify({"erro": erro}), 400

    conn = get_db()
    if buscar_livro(conn, livro_id) is None:
        conn.close()
        return jsonify({"erro": "Livro não encontrado"}), 404
    if conn.execute("SELECT 1 FROM autores WHERE id = ?", (autor_id,)).fetchone() is None:
        conn.close()
        return jsonify({"erro": "Autor informado não existe"}), 404

    conn.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (titulo, ano, autor_id, livro_id),
    )
    conn.commit()
    livro = buscar_livro(conn, livro_id)
    conn.close()
    return jsonify(formatar_livro(livro)), 200


@livros_bp.route("/<int:livro_id>", methods=["DELETE"])
@administrador_obrigatorio
def excluir_livro(livro_id):
    conn = get_db()
    if buscar_livro(conn, livro_id) is None:
        conn.close()
        return jsonify({"erro": "Livro não encontrado"}), 404

    conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
    conn.commit()
    conn.close()
    return jsonify({"mensagem": "Livro excluído com sucesso"}), 200
