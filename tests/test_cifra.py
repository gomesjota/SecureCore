import pytest

from securecore.cifra import cifrar, decifrar


def test_cifrar_exemplo_da_prova():
    assert cifrar("AVL!", 2026) == "xLTCh8KccQ=="


def test_decifrar_exemplo_da_prova():
    assert decifrar("xLTCh8KccQ==", 2026) == "AVL!"


def test_ida_e_volta_com_outra_seed():
    mensagem = "Olá, filial!"
    resultado = cifrar(mensagem, 88)
    assert decifrar(resultado, 88) == mensagem


def test_rejeita_base64_invalido():
    with pytest.raises(ValueError, match="Base64 inválido"):
        decifrar("%%%", 2026)
