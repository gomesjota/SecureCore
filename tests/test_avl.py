import pytest

from securecore.estruturas.avl import AVL


@pytest.mark.parametrize("chaves, caso", [
    ([30, 20, 10], "LL"),
    ([10, 20, 30], "RR"),
    ([30, 10, 20], "LR"),
    ([10, 30, 20], "RL"),
])
def test_rotacao_na_terceira_insercao(chaves, caso):
    arvore = AVL()
    primeira, segunda, terceira = chaves

    assert arvore.inserir(primeira) == []
    assert arvore.inserir(segunda) == []
    assert arvore.inserir(terceira) == [caso]

    assert arvore.raiz.chave == 20
    assert arvore.raiz.esquerda.chave == 10
    assert arvore.raiz.direita.chave == 30
    assert arvore.raiz.altura == 2

def test_busca_e_percursos():
    arvore = AVL()
    for chave in [20, 10, 30]:
        arvore.inserir(chave)

    assert arvore.buscar(30).chave == 30
    assert arvore.buscar(25) is None

    assert arvore.percorrer("pre") == [20, 10, 30]
    assert arvore.percorrer("em") == [10, 20, 30]
    assert arvore.percorrer("pos") == [10, 30, 20]


def test_validacao_detecta_altura_incorreta_em_um_filho():
    arvore = AVL()
    assert arvore.validar()

    for chave in [20, 10, 30]:
        arvore.inserir(chave)

    assert arvore.validar()

    arvore.raiz.esquerda.altura = 5
    assert not arvore.validar()
