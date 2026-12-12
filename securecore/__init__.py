from flask import Flask, request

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

    @app.post("/api/filiais")
    def cadastrar_filial():
        dados = request.get_json(silent=True)
        if not isinstance(dados, dict):
            return {"erro": "Envie um objeto JSON com codigo, nome e seed."}, 400

        codigo = dados.get("codigo")
        nome = dados.get("nome")
        seed = dados.get("seed")

        if not isinstance(codigo, str) or not codigo.strip():
            return {"erro": "Informe o código da filial."}, 400
        if not isinstance(nome, str) or not nome.strip():
            return {"erro": "Informe o nome da filial."}, 400
        if type(seed) is not int or not 1 <= seed <= 10006:
            return {"erro": "A seed deve ser um inteiro de 1 a 10006."}, 400

        codigo = codigo.strip().upper()
        if codigo == "MATRIZ" and seed != 2026:
            return {"erro": "A seed da MATRIZ deve ser 2026."}, 400

        filial = {"codigo": codigo, "nome": nome.strip(), "seed": seed}
        existe = filiais.buscar(codigo) is not None
        filiais.inserir(filial)
        return filial, 200 if existe else 201

    @app.route("/api/filiais/<codigo>", methods=["GET", "DELETE"])
    def consultar_ou_remover_filial(codigo):
        codigo = codigo.strip().upper()
        filial = filiais.buscar(codigo)

        if filial is None:
            return {"erro": "Filial inexistente."}, 404

        if request.method == "DELETE":
            if codigo == "MATRIZ":
                return {"erro": "A filial MATRIZ não pode ser removida."}, 400
            filiais.remover(codigo)

        return filial, 200
    
    return app
