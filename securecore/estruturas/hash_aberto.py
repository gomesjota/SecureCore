REMOVIDA = object()
class HashAberto:
    def __init__(self, capacidade=8):
        if capacidade < 1:
            raise ValueError("A capacidade deve ser positiva.")

        self.slots = [None] * capacidade
        self.quantidade = 0

    def posicao_inicial(self, codigo):
        valor = 0
        for caractere in codigo:
            valor = (valor * 31 + ord(caractere)) % 2147483647

        return valor % len(self.slots)

        def _localizar(self, codigo):
        inicio = self.posicao_inicial(codigo)
        capacidade = len(self.slots)
        primeira_removida = None

        for deslocamento in range(capacidade):
            indice = (inicio + deslocamento) % capacidade
            filial = self.slots[indice]

            if filial is None:
                if primeira_removida is not None:
                    return primeira_removida, False
                return indice, False

            if filial is REMOVIDA:
                if primeira_removida is None:
                    primeira_removida = indice
            elif filial["codigo"] == codigo:
                return indice, True

        return primeira_removida, False

    def inserir(self, filial):
        indice, existe = self._localizar(filial["codigo"])
        if indice is None:
            raise ValueError("A tabela de filiais está cheia.")

        if not existe:
            self.quantidade += 1

        self.slots[indice] = filial.copy()

    def buscar(self, codigo):
        indice, existe = self._localizar(codigo)
        if existe:
            return self.slots[indice]
        return None

    def remover(self, codigo):
        indice, existe = self._localizar(codigo)
        if not existe:
            return False

        self.slots[indice] = REMOVIDA
        self.quantidade -= 1
        return True
