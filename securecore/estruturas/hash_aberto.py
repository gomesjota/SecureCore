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
