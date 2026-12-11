from securecore.estruturas.heap import HeapMinimo


def test_fila_respeita_prioridade_e_ordem_de_chegada():
    fila = HeapMinimo.construir([
        {"texto": "A", "prioridade": 3},
        {"texto": "B", "prioridade": 1},
    ])
    fila.inserir({"texto": "C", "prioridade": 1})

    assert fila.validar()
    assert fila.topo()["texto"] == "B"

    for esperado in ["B", "C", "A"]:
        assert fila.remover()["texto"] == esperado
        assert fila.validar()

    assert fila.topo() is None
    assert fila.remover() is None


def test_validacao_detecta_filho_mais_urgente_que_o_pai():
    fila = HeapMinimo.construir([
        {"texto": "B", "prioridade": 1},
        {"texto": "A", "prioridade": 3},
    ])

    fila.vetor[0], fila.vetor[1] = fila.vetor[1], fila.vetor[0]

    assert not fila.validar()
