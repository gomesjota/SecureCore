class NoRubroNegro:
    def __init__(self, chave, registro):
        self.chave = chave
        self.registro = registro
        self.vermelho = True
        self.pai = None
        self.esquerda = None
        self.direita = None


class RubroNegra:
    def __init__(self):
        self.raiz = None

    def buscar(self, chave):
        atual = self.raiz

        while atual is not None:
            if chave == atual.chave:
                return atual.registro

            if chave < atual.chave:
                atual = atual.esquerda
            else:
                atual = atual.direita

        return None

    def girar_esquerda(self, no):
        topo = no.direita
        if topo is None:
            raise ValueError("A rotação à esquerda exige um filho à direita.")

        no.direita = topo.esquerda
        if no.direita is not None:
            no.direita.pai = no

        topo.pai = no.pai
        if no.pai is None:
            self.raiz = topo
        elif no is no.pai.esquerda:
            no.pai.esquerda = topo
        else:
            no.pai.direita = topo

        topo.esquerda = no
        no.pai = topo

    def girar_direita(self, no):
        topo = no.esquerda
        if topo is None:
            raise ValueError("A rotação à direita exige um filho à esquerda.")

        no.esquerda = topo.direita
        if no.esquerda is not None:
            no.esquerda.pai = no

        topo.pai = no.pai
        if no.pai is None:
            self.raiz = topo
        elif no is no.pai.esquerda:
            no.pai.esquerda = topo
        else:
            no.pai.direita = topo

        topo.direita = no
        no.pai = topo
