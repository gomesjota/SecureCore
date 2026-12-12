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
