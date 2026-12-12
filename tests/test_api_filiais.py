from securecore import criar_app


def test_cadastrar_atualizar_e_remover_filial(tmp_path):
    cliente = criar_app(pasta_dados=tmp_path).test_client()
    filial = {"codigo": "itp", "nome": "Itaipuaçu", "seed": 88}

    cadastro = cliente.post("/api/filiais", json=filial)
    assert cadastro.status_code == 201
    assert cadastro.get_json()["codigo"] == "ITP"

    filial["seed"] = 90
    assert cliente.post("/api/filiais", json=filial).status_code == 200

    consulta = cliente.get("/api/filiais/itp")
    assert consulta.status_code == 200
    assert consulta.get_json()["seed"] == 90
    assert len(cliente.get("/api/filiais").get_json()["filiais"]) == 2

    assert cliente.delete("/api/filiais/ITP").status_code == 200
    assert cliente.get("/api/filiais/ITP").status_code == 404


def test_matriz_protegida_contra_remocao_e_troca_de_seed(tmp_path):
    cliente = criar_app(pasta_dados=tmp_path).test_client()

    remocao = cliente.delete("/api/filiais/matriz")
    assert remocao.status_code == 400
    assert "erro" in remocao.get_json()

    alteracao = {"codigo": "matriz", "nome": "Matriz", "seed": 90}
    assert cliente.post("/api/filiais", json=alteracao).status_code == 400
    assert cliente.get("/api/filiais/MATRIZ").get_json()["seed"] == 2026
