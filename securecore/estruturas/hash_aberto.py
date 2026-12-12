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
        codigo = filial["codigo"]
        indice, existe = self._localizar(codigo)

        if not existe:
            carga_prevista = (self.quantidade + 1) / len(self.slots)
            if carga_prevista > 0.7:
                self._ampliar()
                indice, _ = self._localizar(codigo)

            self.quantidade += 1

        self.slots[indice] = filial.copy()

    def _ampliar(self):
        slots_antigos = self.slots
        self.slots = [None] * (len(slots_antigos) * 2)
        self.quantidade = 0

        for filial in slots_antigos:
            if filial is not None and filial is not REMOVIDA:
                self.inserir(filial)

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

    def posicoes(self):
        resultado = []

        for indice, filial in enumerate(self.slots):
            if filial is None:
                estado = "vazia"
            elif filial is REMOVIDA:
                estado = "removida"
            else:
                estado = "ocupada"

            resultado.append({
                "posicao": indice,
                "estado": estado,
                "filial": filial.copy() if estado == "ocupada" else None,
            })

        return resultado
