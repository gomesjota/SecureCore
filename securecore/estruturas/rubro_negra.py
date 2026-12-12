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

    def inserir(self, chave, registro):
        pai = None
        atual = self.raiz

        while atual is not None:
            pai = atual
            if chave == atual.chave:
                atual.registro = registro
                return
            if chave < atual.chave:
                atual = atual.esquerda
            else:
                atual = atual.direita

        novo = NoRubroNegro(chave, registro)
        novo.pai = pai

        if pai is None:
            self.raiz = novo
        elif chave < pai.chave:
            pai.esquerda = novo
        else:
            pai.direita = novo

        self._corrigir_insercao(novo)

    def _corrigir_insercao(self, no):
        while no.pai is not None and no.pai.vermelho:
            pai = no.pai
            avo = pai.pai
            pai_a_esquerda = pai is avo.esquerda
            tio = avo.direita if pai_a_esquerda else avo.esquerda

            if tio is not None and tio.vermelho:
                pai.vermelho = False
                tio.vermelho = False
                avo.vermelho = True
                no = avo
                continue

            if pai_a_esquerda:
                if no is pai.direita:
                    self.girar_esquerda(pai)
                    pai, no = no, pai
                pai.vermelho = False
                avo.vermelho = True
                self.girar_direita(avo)
            else:
                if no is pai.esquerda:
                    self.girar_direita(pai)
                    pai, no = no, pai
                pai.vermelho = False
                avo.vermelho = True
                self.girar_esquerda(avo)

        self.raiz.vermelho = False

    def listar(self, de=None, ate=None):
        registros = []

        def visitar(no):
            if no is None:
                return

            if de is None or no.chave > de:
                visitar(no.esquerda)

            if (de is None or de <= no.chave) and (ate is None or no.chave <= ate):
                registros.append(no.registro)

            if ate is None or no.chave < ate:
                visitar(no.direita)

        visitar(self.raiz)
        return registros

    def validar(self):
        if self.raiz is not None and self.raiz.vermelho:
            return False

        def altura_preta(no):
            if no is None:
                return 1

            if type(no.vermelho) is not bool:
                return -1

            if no.vermelho:
                for filho in (no.esquerda, no.direita):
                    if filho is not None and filho.vermelho:
                        return -1

            esquerda = altura_preta(no.esquerda)
            direita = altura_preta(no.direita)

            if esquerda == -1 or direita == -1 or esquerda != direita:
                return -1

            if no.vermelho:
                return esquerda
            return esquerda + 1

        return altura_preta(self.raiz) != -1
