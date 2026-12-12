from flask import Flask

from .estruturas.hash_aberto import HashAberto


def criar_app():
    app = Flask(__name__)

    filiais = HashAberto()
    filiais.inserir({
        "codigo": "MATRIZ",
        "nome": "Matriz",
        "seed": 2026,
    })
    app.extensions["filiais"] = filiais

    @app.get("/")
    def inicio():
        return "SecureCore Enterprise"

    @app.get("/api/filiais")
    def listar_filiais():
        posicoes = filiais.posicoes()
        cadastradas = [
            posicao["filial"]
            for posicao in posicoes
            if posicao["estado"] == "ocupada"
        ]
        return {"filiais": cadastradas, "posicoes": posicoes}

    return app
