from securecore.estruturas.hash_aberto import HashAberto


def filial(codigo, seed=1):
    return {"codigo": codigo, "nome": f"Filial {codigo}", "seed": seed}


def test_busca_e_atualizacao_depois_de_uma_colisao():
    tabela = HashAberto()
    tabela.inserir(filial("A"))
    tabela.inserir(filial("I"))

    assert tabela.posicao_inicial("A") == tabela.posicao_inicial("I")
    assert tabela.remover("A")
    assert tabela.buscar("A") is None
    assert tabela.buscar("I") == filial("I")

    tabela.inserir(filial("I", seed=88))
    assert tabela.buscar("I") == filial("I", seed=88)
    assert tabela.quantidade == 1


def test_sexta_filial_amplia_a_tabela_e_preserva_os_cadastros():
    tabela = HashAberto()

    for codigo in "ABCDE":
        tabela.inserir(filial(codigo))

    assert len(tabela.slots) == 8

    tabela.inserir(filial("F"))

    assert len(tabela.slots) == 16
    assert tabela.quantidade == 6
    for codigo in "ABCDEF":
        assert tabela.buscar(codigo) == filial(codigo)
