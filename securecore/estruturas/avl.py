class NoAVL:
    def __init__(self, chave):
        self.chave = chave
        self.esquerda = None
        self.direita = None
        self.altura = 1


class AVL:
    def __init__(self):
        self.raiz = None
        
    def altura(self, no):
        if no is None:
            return 0
        return no.altura

    def atualizar_altura(self, no):
        no.altura = 1 + max(self.altura(no.esquerda), self.altura(no.direita))

    def fator_equilibrio(self, no):
        return self.altura(no.esquerda) - self.altura(no.direita)

    def girar_direita(self, no):
        nova_raiz = no.esquerda
        no.esquerda = nova_raiz.direita
        nova_raiz.direita = no

        self.atualizar_altura(no)
        self.atualizar_altura(nova_raiz)
        return nova_raiz

    def girar_esquerda(self, no):
        nova_raiz = no.direita
        no.direita = nova_raiz.esquerda
        nova_raiz.esquerda = no

        self.atualizar_altura(no)
        self.atualizar_altura(nova_raiz)
        return nova_raiz

    def girar_esquerda(self, no):
        nova_raiz = no.direita
        no.direita = nova_raiz.esquerda
        nova_raiz.esquerda = no

        self.atualizar_altura(no)
        self.atualizar_altura(nova_raiz)
        return nova_raiz
