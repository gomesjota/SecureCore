from .estruturas.avl import AVL


def gerar_arvore(tamanho, seed):
    arvore = AVL()

    for i in range(tamanho):
        chave = (i * 31 + seed) % 10007
        arvore.inserir(chave)

    return arvore

def calcular_deslocamentos(arvore):
    pre_ordem = arvore.percorrer("pre")
    pos_ordem = arvore.percorrer("pos")

    deslocamentos = []
    for chave_pre, chave_pos in zip(pre_ordem, pos_ordem):
        deslocamentos.append((chave_pre + chave_pos) % 256)

    return deslocamentos
