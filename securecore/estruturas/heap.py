class HeapMinimo:
    def __init__(self):
        self.vetor = []
        self.proxima_chegada = 0

    def _ordem(self, indice):
        mensagem = self.vetor[indice]
        return mensagem["prioridade"], mensagem["chegada"]

    def inserir(self, mensagem):
        prioridade = mensagem.get("prioridade")
        if type(prioridade) is not int or not 1 <= prioridade <= 5:
            raise ValueError("A prioridade deve ser um inteiro de 1 a 5.")

        entrada = mensagem.copy()
        entrada["chegada"] = self.proxima_chegada
        self.proxima_chegada += 1
        self.vetor.append(entrada)

        indice = len(self.vetor) - 1
        while indice > 0:
            pai = (indice - 1) // 2
            if self._ordem(pai) <= self._ordem(indice):
                break

            self.vetor[pai], self.vetor[indice] = (
                self.vetor[indice], self.vetor[pai]
            )
            indice = pai

    def topo(self):
        if not self.vetor:
            return None
        return self.vetor[0]

    def remover(self):
        if not self.vetor:
            return None

        primeira = self.vetor[0]
        ultima = self.vetor.pop()

        if self.vetor:
            self.vetor[0] = ultima
            self._descer(0)

        return primeira

    def _descer(self, indice):
        tamanho = len(self.vetor)

        while 2 * indice + 1 < tamanho:
            filho = 2 * indice + 1
            direito = filho + 1

            if direito < tamanho and self._ordem(direito) < self._ordem(filho):
                filho = direito

            if self._ordem(indice) <= self._ordem(filho):
                break

            self.vetor[indice], self.vetor[filho] = (
                self.vetor[filho], self.vetor[indice]
            )
            indice = filho

    @classmethod
    def construir(cls, mensagens):
        heap = cls()

        for chegada, mensagem in enumerate(mensagens):
            prioridade = mensagem.get("prioridade")
            if type(prioridade) is not int or not 1 <= prioridade <= 5:
                raise ValueError("A prioridade deve ser um inteiro de 1 a 5.")

            entrada = mensagem.copy()
            entrada["chegada"] = chegada
            heap.vetor.append(entrada)

        heap.proxima_chegada = len(heap.vetor)

        ultimo_pai = len(heap.vetor) // 2 - 1
        for indice in range(ultimo_pai, -1, -1):
            heap._descer(indice)

        return heap

    def validar(self):
        for filho in range(1, len(self.vetor)):
            pai = (filho - 1) // 2
            if self._ordem(pai) > self._ordem(filho):
                return False

        return True
