<!-- Autor: Ian Guilherme Oliveira Clauhs -->
# API REST - Biblioteca

API REST em **Python + Flask + SQLite** com Blueprints e autenticação **JWT**.
Autor: Ian Guilherme Oliveira Clauhs

## Como executar

```bash
python -m venv venv
venv\Scripts\activate        # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python app.py
```

O banco `biblioteca.db` é criado automaticamente. A API sobe em `http://127.0.0.1:5000`.

## Rotas

| Método | Endpoint | Auth | Descrição |
|---|---|---|---|
| GET | /autores | - | Lista autores |
| GET | /autores/<id> | - | Consulta autor |
| POST | /autores | - | Cadastra autor |
| PUT | /autores/<id> | - | Atualiza autor |
| DELETE | /autores/<id> | - | Exclui autor (409 se tiver livros) |
| GET | /livros | - | Lista livros com dados do autor (JOIN) |
| GET | /livros/<id> | - | Consulta livro com autor |
| POST | /livros | Administrador | Cadastra livro |
| PUT | /livros/<id> | Administrador | Atualiza livro |
| DELETE | /livros/<id> | Administrador | Exclui livro |
| POST | /cadastro | - | Cadastra usuário (`perfil`: usuario ou administrador) |
| POST | /login | - | Retorna o JWT |
| GET | /perfil | Token | Dados do usuário autenticado |

Envie o token no header: `Authorization: Bearer <token>`

## Exemplos de body

```json
POST /cadastro  {"nome": "Admin", "email": "admin@email.com", "senha": "123456", "perfil": "administrador"}
POST /login     {"email": "admin@email.com", "senha": "123456"}
POST /autores   {"nome": "Machado de Assis", "nacionalidade": "Brasileira"}
POST /livros    {"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}
```

## Códigos HTTP usados

200 OK, 201 Created, 400 dados inválidos, 401 sem token/token inválido ou credenciais erradas,
403 sem permissão, 404 não encontrado, 409 conflito (e-mail duplicado / autor com livros).
