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
        
    def inserir(self, chave):
        rotacoes = []
        self.raiz = self._inserir(self.raiz, chave, rotacoes)
        return rotacoes

    def _inserir(self, no, chave, rotacoes):
        if no is None:
            return NoAVL(chave)

        if chave < no.chave:
            no.esquerda = self._inserir(no.esquerda, chave, rotacoes)
        elif chave > no.chave:
            no.direita = self._inserir(no.direita, chave, rotacoes)
        else:
            return no

        self.atualizar_altura(no)
        fator = self.fator_equilibrio(no)

        if fator > 1:
            if chave > no.esquerda.chave:
                rotacoes.append("LR")
                no.esquerda = self.girar_esquerda(no.esquerda)
            else:
                rotacoes.append("LL")
            return self.girar_direita(no)

        if fator < -1:
            if chave < no.direita.chave:
                rotacoes.append("RL")
                no.direita = self.girar_direita(no.direita)
            else:
                rotacoes.append("RR")
            return self.girar_esquerda(no)

        return no

    def buscar(self, chave):
        atual = self.raiz

        while atual is not None:
            if chave == atual.chave:
                return atual

            if chave < atual.chave:
                atual = atual.esquerda
            else:
                atual = atual.direita

        return None

    def percorrer(self, ordem):
        if ordem not in ("pre", "em", "pos"):
            raise ValueError("Escolha pre, em ou pos.")

        chaves = []

        def visitar(no):
            if no is None:
                return

            if ordem == "pre":
                chaves.append(no.chave)

            visitar(no.esquerda)

            if ordem == "em":
                chaves.append(no.chave)

            visitar(no.direita)

            if ordem == "pos":
                chaves.append(no.chave)

        visitar(self.raiz)
        return chaves

    def validar(self):
        def conferir_altura(no):
            if no is None:
                return 0

            esquerda = conferir_altura(no.esquerda)
            direita = conferir_altura(no.direita)

            if esquerda == -1 or direita == -1:
                return -1

            altura_real = 1 + max(esquerda, direita)
            if abs(esquerda - direita) > 1 or no.altura != altura_real:
                return -1

            return altura_real

        return conferir_altura(self.raiz) != -1
