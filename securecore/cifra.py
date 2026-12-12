import base64
from .estruturas.avl import AVL


def retratar_no(no, caracteres):
    if no is None:
        return None

    return {
        "chave": no.chave,
        "letra": caracteres[no.chave],
        "esquerda": retratar_no(no.esquerda, caracteres),
        "direita": retratar_no(no.direita, caracteres),
    }


def gerar_arvore(tamanho, seed, *, texto=None, passos=None):
    arvore = AVL()
    caracteres = {}

    for i in range(tamanho):
        chave = (i * 31 + seed) % 10007
        rotacoes = arvore.inserir(chave)

        if passos is not None:
            letra = texto[i]
            caracteres[chave] = letra
            passos.append({
                "chave": chave,
                "letra": letra,
                "rotacoes": rotacoes,
                "arvore": retratar_no(arvore.raiz, caracteres),
                "em": arvore.percorrer("em"),
                "pre": arvore.percorrer("pre"),
            })

    return arvore

def calcular_deslocamentos(arvore):
    pre_ordem = arvore.percorrer("pre")
    pos_ordem = arvore.percorrer("pos")

    deslocamentos = []
    for chave_pre, chave_pos in zip(pre_ordem, pos_ordem):
        deslocamentos.append((chave_pre + chave_pos) % 256)

    return deslocamentos

def cifrar(texto, seed):
    if not isinstance(texto, str) or not 1 <= len(texto) <= 100:
        raise ValueError("Informe uma mensagem de 1 a 100 caracteres.")

    arvore = gerar_arvore(len(texto), seed)
    deslocamentos = calcular_deslocamentos(arvore)

    caracteres = []
    for letra, deslocamento in zip(texto, deslocamentos):
        codigo = (ord(letra) + deslocamento) % 1114112
        caracteres.append(chr(codigo))

    try:
        dados = "".join(caracteres).encode("utf-8")
    except UnicodeEncodeError as erro:
        raise ValueError("A cifra gerou um caractere inválido para UTF-8.") from erro

    return base64.b64encode(dados).decode("ascii")

def decifrar(texto_base64, seed):
    if not isinstance(texto_base64, str) or not texto_base64:
        raise ValueError("Informe o texto cifrado em Base64.")

    try:
        dados = base64.b64decode(texto_base64, validate=True)
        texto_cifrado = dados.decode("utf-8")
    except ValueError as erro:
        raise ValueError("Base64 inválido ou conteúdo incompatível com UTF-8.") from erro

    if not 1 <= len(texto_cifrado) <= 100:
        raise ValueError("A mensagem deve ter de 1 a 100 caracteres.")

    arvore = gerar_arvore(len(texto_cifrado), seed)
    deslocamentos = calcular_deslocamentos(arvore)

    caracteres = []
    for letra, deslocamento in zip(texto_cifrado, deslocamentos):
        codigo = (ord(letra) - deslocamento) % 1114112
        if 0xD800 <= codigo <= 0xDFFF:
            raise ValueError("A decifragem gerou um caractere inválido para UTF-8.")
        caracteres.append(chr(codigo))

    return "".join(caracteres)

def detalhar_passos(texto, modo, seed):
    if modo == "decifrar":
        texto = base64.b64decode(texto, validate=True).decode("utf-8")

    passos = []
    arvore = gerar_arvore(len(texto), seed, texto=texto, passos=passos)
    pre = arvore.percorrer("pre")
    pos = arvore.percorrer("pos")

    for i, passo in enumerate(passos):
        original = ord(passo["letra"])
        shift = (pre[i] + pos[i]) % 256

        if modo == "cifrar":
            codigo = (original + shift) % 1114112
        else:
            codigo = (original - shift) % 1114112

        passo.update(
            codigo_original=original,
            k_pre=pre[i],
            k_pos=pos[i],
            shift=shift,
            codigo=codigo,
        )

    return passos