from .estruturas.avl import AVL


def gerar_arvore(tamanho, seed):
    arvore = AVL()

    for i in range(tamanho):
        chave = (i * 31 + seed) % 10007
        arvore.inserir(chave)

    return arvore
