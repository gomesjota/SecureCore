from io import BytesIO

import pytest

from securecore import criar_app


@pytest.mark.parametrize("formato", ["txt", "bat"])
def test_simular_exportar_importar_e_decifrar(tmp_path, formato):
    cliente = criar_app(pasta_dados=tmp_path).test_client()
    mensagem = {"texto": "AVL!", "modo": "cifrar", "filial": "MATRIZ"}

    resposta = cliente.post("/api/simular", json=mensagem)
    assert resposta.status_code == 200
    simulacao = resposta.get_json()
    assert simulacao["resultado"] == "xLTCh8KccQ=="
    assert len(simulacao["passos"]) == 4
    assert simulacao["passos"][2]["rotacoes"] == ["RR"]
    assert simulacao["passos"][2]["arvore"]["chave"] == 2057

    rota = f"/api/historico/{simulacao['id']}/exportar"
    arquivo = cliente.get(rota, query_string={"formato": formato})
    assert arquivo.status_code == 200

    importacao = cliente.post(
        "/api/importar",
        data={"arquivo": (BytesIO(arquivo.data), f"mensagem.{formato}")},
    )
    assert importacao.status_code == 200
    texto_importado = importacao.get_json()["texto"]
    assert texto_importado == simulacao["resultado"]

    resposta = cliente.post("/api/processar", json={
        "texto": texto_importado,
        "modo": "decifrar",
        "filial": "MATRIZ",
    })
    assert resposta.status_code == 200
    assert resposta.get_json()["resultado"] == "AVL!"

    historico = cliente.get("/api/historico").get_json()["registros"]
    assert [item["modo"] for item in historico] == ["cifrar", "decifrar"]


def test_fila_preserva_ordem_e_historico_apos_reinicio(tmp_path):
    cliente = criar_app(pasta_dados=tmp_path).test_client()

    for texto, prioridade in [("A", 3), ("B", 1), ("C", 1)]:
        resposta = cliente.post("/api/fila", json={
            "texto": texto,
            "modo": "cifrar",
            "filial": "MATRIZ",
            "prioridade": prioridade,
        })
        assert resposta.status_code == 201

    cliente = criar_app(pasta_dados=tmp_path).test_client()
    resposta = cliente.post("/api/fila/processar")
    assert resposta.status_code == 200
    assert resposta.get_json()["registros"][0]["texto"] == "B"

    resposta = cliente.post("/api/fila/processar?todos=1")
    assert resposta.status_code == 200
    assert [item["texto"] for item in resposta.get_json()["registros"]] == ["C", "A"]

    cliente = criar_app(pasta_dados=tmp_path).test_client()
    assert cliente.get("/api/fila").get_json()["fila"] == []

    resposta = cliente.get("/api/historico?de=2&ate=3")
    assert resposta.status_code == 200
    assert [item["texto"] for item in resposta.get_json()["registros"]] == ["C", "A"]
