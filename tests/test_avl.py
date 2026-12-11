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
