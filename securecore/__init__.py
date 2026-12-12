import json
from pathlib import Path

from .estruturas.hash_aberto import REMOVIDA
from datetime import datetime, timezone
from threading import Lock

from flask import Flask, Response, render_template, request

from .cifra import cifrar, decifrar, detalhar_passos
from .estruturas.hash_aberto import HashAberto
from .estruturas.heap import HeapMinimo
from .estruturas.rubro_negra import RubroNegra


def criar_app(pasta_dados=None):
    app = Flask(__name__)

    filiais = HashAberto()
    filiais.inserir({
        "codigo": "MATRIZ",
        "nome": "Matriz",
        "seed": 2026,
    })
    app.extensions["filiais"] = filiais
    fila = HeapMinimo()
    app.extensions["fila"] = fila
    historico = RubroNegra()
    trava_historico = Lock()
    ultimo_id = 0
    app.extensions["historico"] = historico
    pasta = Path(pasta_dados) if pasta_dados is not None else Path(app.instance_path)
    arquivo_estado = pasta / "estado.json"
    trava_estado = Lock()

    def salvar_estado():
        dados = {
            "filiais": filiais.posicoes(),
            "fila": fila.vetor,
            "proxima_chegada": fila.proxima_chegada,
            "historico": historico.listar(),
            "ultimo_id": ultimo_id,
        }

        pasta.mkdir(parents=True, exist_ok=True)
        temporario = arquivo_estado.with_suffix(".tmp")
        temporario.write_text(json.dumps(dados), encoding="utf-8")
        temporario.replace(arquivo_estado)

    def carregar_estado():
        nonlocal ultimo_id

        dados = json.loads(arquivo_estado.read_text(encoding="utf-8"))

        posicoes = dados["filiais"]
        filiais.slots = [None] * len(posicoes)
        filiais.quantidade = 0

        for posicao in posicoes:
            indice = posicao["posicao"]
            if posicao["estado"] == "ocupada":
                filiais.slots[indice] = posicao["filial"]
                filiais.quantidade += 1
            elif posicao["estado"] == "removida":
                filiais.slots[indice] = REMOVIDA

        fila.vetor = dados["fila"]
        fila.proxima_chegada = dados["proxima_chegada"]

        historico.raiz = None
        for registro in dados["historico"]:
            historico.inserir(registro["id"], registro)

        ultimo_id = dados["ultimo_id"]

    if arquivo_estado.exists():
        carregar_estado()
    else:
        salvar_estado()

    @app.before_request
    def iniciar_acesso():
        trava_estado.acquire()

    @app.after_request
    def persistir_alteracao(resposta):
        altera_estado = request.method in ("POST", "DELETE")
        if altera_estado and request.endpoint != "importar_arquivo":
            if 200 <= resposta.status_code < 300:
                try:
                    salvar_estado()
                except OSError:
                    carregar_estado()
                    falha = app.json.response(
                        {"erro": "Não foi possível salvar os dados no disco."}
                    )
                    falha.status_code = 500
                    return falha
                    return app.json.response(
                        {"erro": "Não foi possível salvar os dados no disco."}
                    ), 500
        return resposta

    @app.teardown_request
    def finalizar_acesso(erro):
        if erro is not None and request.method in ("POST", "DELETE"):
            try:
                carregar_estado()
            finally:
                trava_estado.release()
        else:
            trava_estado.release()
    
    @app.get("/")
    def inicio():
        return render_template("inicio.html")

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

    def gravar_registro(texto, modo, filial, resultado):
        nonlocal ultimo_id

        with trava_historico:
            ultimo_id += 1
            registro = {
                "id": ultimo_id,
                "data_hora": datetime.now(timezone.utc).isoformat(),
                "texto": texto,
                "modo": modo,
                "filial": filial["codigo"],
                "seed": filial["seed"],
                "resultado": resultado,
            }
            historico.inserir(ultimo_id, registro)
            return registro

    @app.post("/api/simular")
    @app.post("/api/processar")
    def processar():
        dados = request.get_json(silent=True)
        if not isinstance(dados, dict):
            return {"erro": "Envie um objeto JSON."}, 400

        modo = dados.get("modo")
        if modo not in ("cifrar", "decifrar"):
            return {"erro": "Escolha cifrar ou decifrar."}, 400

        codigo = dados.get("filial")
        if not isinstance(codigo, str) or not codigo.strip():
            return {"erro": "Informe o código da filial."}, 400

        filial = filiais.buscar(codigo.strip().upper())
        if filial is None:
            return {"erro": "Filial inexistente."}, 404

        texto = dados.get("texto")
        operacao = cifrar if modo == "cifrar" else decifrar
        try:
            resultado = operacao(texto, filial["seed"])
        except ValueError as erro:
            return {"erro": str(erro)}, 400

        if request.path == "/api/simular":
            passos = detalhar_passos(texto, modo, filial["seed"])
            registro = gravar_registro(texto, modo, filial, resultado)
            return {**registro, "passos": passos}

        return gravar_registro(texto, modo, filial, resultado)

    @app.get("/api/historico")
    def listar_historico():
        de = request.args.get("de")
        ate = request.args.get("ate")

        try:
            inicio = int(de) if de is not None else None
            fim = int(ate) if ate is not None else None
        except ValueError:
            return {"erro": "Os limites de ID devem ser números inteiros."}, 400

        if inicio is not None and fim is not None and inicio > fim:
            return {"erro": "O ID inicial deve ser menor ou igual ao final."}, 400

        with trava_historico:
            registros = historico.listar(inicio, fim)

        return {"registros": registros}

    @app.get("/api/historico/<int:id>")
    def consultar_registro(id):
        with trava_historico:
            registro = historico.buscar(id)

        if registro is None:
            return {"erro": "Registro inexistente."}, 404

        return registro

    @app.get("/api/fila")
    def listar_fila():
        return {"fila": fila.vetor, "topo": fila.topo()}

    @app.post("/api/fila")
    def enfileirar():
        dados = request.get_json(silent=True)
        if not isinstance(dados, dict):
            return {"erro": "Envie um objeto JSON."}, 400

        modo = dados.get("modo")
        if modo not in ("cifrar", "decifrar"):
            return {"erro": "Escolha cifrar ou decifrar."}, 400

        codigo = dados.get("filial")
        if not isinstance(codigo, str) or not codigo.strip():
            return {"erro": "Informe o código da filial."}, 400

        filial = filiais.buscar(codigo.strip().upper())
        if filial is None:
            return {"erro": "Filial inexistente."}, 404

        texto = dados.get("texto")
        mensagem = {
            "texto": texto,
            "modo": modo,
            "filial": filial["codigo"],
            "seed": filial["seed"],
            "prioridade": dados.get("prioridade"),
        }

        try:
            operacao = cifrar if modo == "cifrar" else decifrar
            operacao(texto, filial["seed"])
            fila.inserir(mensagem)
        except ValueError as erro:
            return {"erro": str(erro)}, 400

        return mensagem, 201

    @app.post("/api/fila/processar")
    def processar_fila():
        todos = request.args.get("todos", "0")
        if todos not in ("0", "1"):
            return {"erro": "O parâmetro todos deve ser 0 ou 1."}, 400

        if fila.topo() is None:
            return {"erro": "A fila está vazia."}, 404

        registros = []

        while fila.topo() is not None:
            mensagem = fila.topo()
            operacao = cifrar if mensagem["modo"] == "cifrar" else decifrar
            resultado = operacao(mensagem["texto"], mensagem["seed"])

            filial_da_mensagem = {
                "codigo": mensagem["filial"],
                "seed": mensagem["seed"],
            }
            registro = gravar_registro(
                mensagem["texto"],
                mensagem["modo"],
                filial_da_mensagem,
                resultado,
            )
            fila.remover()
            registros.append(registro)

            if todos == "0":
                break

        return {"registros": registros}

    @app.get("/api/historico/<int:id>/exportar")
    def exportar_registro(id):
        formato = request.args.get("formato", "txt")
        if formato not in ("txt", "bat"):
            return {"erro": "Escolha o formato txt ou bat."}, 400

        with trava_historico:
            registro = historico.buscar(id)

        if registro is None:
            return {"erro": "Registro inexistente."}, 404

        conteudo = registro["resultado"]

        if formato == "bat":
            partes = ["@echo off\r\nexit /b 0\r\n:: SecureCore\r\n"]
            for caractere in conteudo:
                if caractere == "%":
                    partes.append("%%")
                elif caractere in "&|<>^":
                    partes.append("^" + caractere)
                else:
                    partes.append(caractere)
            conteudo = "".join(partes)

        nome = f"securecore-{id}.{formato}"
        return Response(
            conteudo.encode("utf-8"),
            mimetype="application/octet-stream",
            headers={"Content-Disposition": f'attachment; filename="{nome}"'},
        )

    @app.post("/api/importar")
    def importar_arquivo():
        arquivo = request.files.get("arquivo")
        if arquivo is None or not arquivo.filename:
            return {"erro": "Selecione um arquivo .txt ou .bat."}, 400

        nome = arquivo.filename.lower()
        if not nome.endswith((".txt", ".bat")):
            return {"erro": "O arquivo deve ter extensão .txt ou .bat."}, 400

        # Os arquivos exportados para mensagens de até 100 caracteres
        # ficam abaixo de 4 KiB, mesmo com o cabeçalho e os escapes.
        dados = arquivo.read(4097)
        if len(dados) > 4096:
            return {"erro": "Arquivo grande demais para uma mensagem."}, 400

        try:
            texto = dados.decode("utf-8-sig")
        except UnicodeDecodeError:
            return {"erro": "O arquivo precisa estar em UTF-8."}, 400

        if nome.endswith(".bat"):
            cabecalho = "@echo off\r\nexit /b 0\r\n:: SecureCore\r\n"
            if not texto.startswith(cabecalho):
                return {"erro": "Cabeçalho de arquivo BAT inválido."}, 400

            corpo = texto[len(cabecalho):]
            partes = []
            i = 0

            while i < len(corpo):
                caractere = corpo[i]

                if caractere in "^%":
                    permitidos = "&|<>^" if caractere == "^" else "%"
                    if i + 1 >= len(corpo) or corpo[i + 1] not in permitidos:
                        return {"erro": "Escape inválido no arquivo BAT."}, 400
                    i += 1
                    caractere = corpo[i]

                partes.append(caractere)
                i += 1

            texto = "".join(partes)

        if not texto:
            return {"erro": "O arquivo está vazio."}, 400

        return {"texto": texto}
    
    return app
