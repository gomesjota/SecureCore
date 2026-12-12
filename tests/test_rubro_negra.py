import pytest

from securecore.estruturas.rubro_negra import RubroNegra


@pytest.mark.parametrize("ids", [
    [10, 20, 30, 40],
    [40, 30, 20, 10],
    [30, 10, 20, 40],
    [10, 30, 20, 40],
])
def test_insercao_busca_e_intervalo(ids):
    arvore = RubroNegra()

    for chave in ids:
        arvore.inserir(chave, {"id": chave})
        assert arvore.validar()

    assert arvore.buscar(30) == {"id": 30}
    assert arvore.buscar(99) is None
    assert [item["id"] for item in arvore.listar()] == [10, 20, 30, 40]
    assert arvore.listar(de=20, ate=30) == [{"id": 20}, {"id": 30}]


def test_validacao_detecta_caminhos_com_alturas_pretas_diferentes():
    arvore = RubroNegra()
    for chave in [20, 10, 30]:
        arvore.inserir(chave, {"id": chave})

    assert arvore.validar()
    arvore.raiz.esquerda.vermelho = False
    assert not arvore.validar()
