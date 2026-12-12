const porId = (id) => document.getElementById(id);

function modoAtual() {
    return document.querySelector('input[name="modo"]:checked').value;
}

function dadosMensagem() {
    return {
        texto: porId("texto").value,
        modo: modoAtual(),
        filial: porId("filial").value,
        prioridade: Number(porId("prioridade").value),
    };
}

function atualizarContador() {
    const decifrar = modoAtual() === "decifrar";
    const quantidade = Array.from(porId("texto").value).length;

    porId("rotulo-texto").textContent = decifrar
        ? "Texto cifrado em Base64"
        : "Mensagem";

    porId("contador").textContent = decifrar
        ? `${quantidade} caracteres em Base64`
        : `${quantidade} / 100`;
}

async function chamarApi(rota, metodo = "GET", dados) {
    const opcoes = { method: metodo };

    if (dados instanceof FormData) {
        opcoes.body = dados;
    } else if (dados !== undefined) {
        opcoes.headers = { "Content-Type": "application/json" };
        opcoes.body = JSON.stringify(dados);
    }

    const resposta = await fetch(`/api${rota}`, opcoes);
    const conteudo = await resposta.json();

    if (!resposta.ok) {
        throw new Error(conteudo.erro || "Não foi possível concluir a operação.");
    }

    return conteudo;
}

function mostrarResultado(registro) {
    const cifrado = registro.modo === "cifrar";
    porId("tipo-resultado").textContent = cifrado ? "Base64" : "Texto original";
    porId("resultado").textContent = registro.resultado;

    const exportar = `/api/historico/${registro.id}/exportar`;
    porId("exportar-txt").href = `${exportar}?formato=txt`;
    porId("exportar-bat").href = `${exportar}?formato=bat`;

    const operacao = cifrado ? "Cifragem" : "Decifragem";
    const data = new Date(registro.data_hora).toLocaleString("pt-BR");
    const titulo = `SecureCore — ${operacao}`;
    const mensagem = `${titulo}\n${data}\n${registro.resultado}`;

    porId("compartilhar-whatsapp").href =
        `https://wa.me/?text=${encodeURIComponent(mensagem)}`;
    porId("compartilhar-email").href =
        `mailto:?subject=${encodeURIComponent(titulo)}&body=${encodeURIComponent(mensagem)}`;

    porId("acoes-resultado").hidden = false;
}

function aoClicar(id, acao) {
    const botao = porId(id);

    botao.addEventListener("click", async () => {
        botao.disabled = true;
        porId("aviso").textContent = "";

        try {
            await acao();
        } catch (erro) {
            porId("aviso").textContent = erro.message;
        } finally {
            botao.disabled = false;
        }
    });
}

porId("texto").addEventListener("input", atualizarContador);

for (const radio of document.querySelectorAll('input[name="modo"]')) {
    radio.addEventListener("change", atualizarContador);
}

aoClicar("selecionar", () => {
    porId("texto").focus();
    porId("texto").select();
});

aoClicar("limpar", () => {
    porId("texto").value = "";
    atualizarContador();
    porId("texto").focus();
});

aoClicar("colar", async () => {
    try {
        porId("texto").value = await navigator.clipboard.readText();
    } catch {
        throw new Error("Clique no campo de mensagem e pressione Ctrl+V para colar.");
    }
    atualizarContador();
});

aoClicar("carregar", () => porId("arquivo").click());

porId("arquivo").addEventListener("change", async (evento) => {
    const arquivo = evento.target.files[0];
    if (!arquivo) return;

    const dados = new FormData();
    dados.append("arquivo", arquivo);

    try {
        const resposta = await chamarApi("/importar", "POST", dados);
        document.querySelector('input[name="modo"][value="decifrar"]').checked = true;
        porId("texto").value = resposta.texto;
        atualizarContador();
        porId("aviso").textContent = "Arquivo carregado para decifrar.";
    } catch (erro) {
        porId("aviso").textContent = erro.message;
    } finally {
        evento.target.value = "";
    }
});

aoClicar("instantaneo", async () => {
    const registro = await chamarApi("/processar", "POST", dadosMensagem());
    mostrarResultado(registro);
    document.dispatchEvent(new Event("historico-atualizado"));
});

aoClicar("enfileirar", async () => {
    await chamarApi("/fila", "POST", dadosMensagem());
    porId("aviso").textContent = "Mensagem adicionada à fila.";
    document.dispatchEvent(new Event("fila-atualizada"));
});

aoClicar("copiar-resultado", async () => {
    await navigator.clipboard.writeText(porId("resultado").textContent);
    porId("aviso").textContent = "Resultado copiado.";
});

atualizarContador();
