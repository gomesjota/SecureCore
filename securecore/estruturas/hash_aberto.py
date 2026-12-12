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

        for deslocamento in range(capacidade):
            indice = (inicio + deslocamento) % capacidade
            filial = self.slots[indice]

            if filial is None or filial["codigo"] == codigo:
                return indice

        return None

    def inserir(self, filial):
        indice = self._localizar(filial["codigo"])
        if indice is None:
            raise ValueError("A tabela de filiais está cheia.")

        if self.slots[indice] is None:
            self.quantidade += 1

        self.slots[indice] = filial.copy()

    def buscar(self, codigo):
        indice = self._localizar(codigo)
        if indice is None:
            return None

        return self.slots[indice]
