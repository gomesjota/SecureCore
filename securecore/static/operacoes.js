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

const svgArvore = porId("arvore");
let larguraArvore = 600;
let alturaArvore = 280;
let zoomArvore = 1;
let centroX = 300;
let centroY = 140;
let arrasteArvore = null;

function criarElementoSvg(nome, atributos) {
    const elemento = document.createElementNS("http://www.w3.org/2000/svg", nome);
    for (const [chave, valor] of Object.entries(atributos)) {
        elemento.setAttribute(chave, valor);
    }
    return elemento;
}

function atualizarVisaoArvore() {
    const largura = larguraArvore / zoomArvore;
    const altura = alturaArvore / zoomArvore;
    const x = centroX - largura / 2;
    const y = centroY - altura / 2;
    svgArvore.setAttribute("viewBox", `${x} ${y} ${largura} ${altura}`);
}

function centralizarArvore() {
    zoomArvore = 1;
    centroX = larguraArvore / 2;
    centroY = alturaArvore / 2;
    atualizarVisaoArvore();
}

function desenharArvore(passo) {
    svgArvore.replaceChildren();
    if (!passo || !passo.arvore) return;

    const nos = [];
    let maiorNivel = 0;

    function posicionar(no, nivel, pai) {
        if (!no) return;

        const ponto = { no, pai, x: 0, y: 42 + nivel * 88 };
        posicionar(no.esquerda, nivel + 1, ponto);

        ponto.x = 48 + nos.length * 82;
        nos.push(ponto);
        maiorNivel = Math.max(maiorNivel, nivel);

        posicionar(no.direita, nivel + 1, ponto);
    }

    posicionar(passo.arvore, 0, null);
    larguraArvore = 96 + (nos.length - 1) * 82;
    alturaArvore = 98 + maiorNivel * 88;

    // Desenha as ligações primeiro para que fiquem atrás dos círculos.
    for (const ponto of nos) {
        if (!ponto.pai) continue;
        svgArvore.append(criarElementoSvg("line", {
            x1: ponto.pai.x, y1: ponto.pai.y,
            x2: ponto.x, y2: ponto.y,
            stroke: "#81917d", "stroke-width": 2,
        }));
    }

    for (const { no, pai, x, y } of nos) {
        const atual = no.chave === passo.chave;

        // O anel identifica a raiz mesmo quando ela também é o nó atual.
        if (!pai) {
            svgArvore.append(criarElementoSvg("circle", {
                cx: x, cy: y, r: 27, fill: "none",
                stroke: "#a37326", "stroke-width": 3,
            }));
        }

        svgArvore.append(criarElementoSvg("circle", {
            cx: x, cy: y, r: 21,
            fill: atual ? "#dcec9d" : "#365346",
        }));

        const letra = criarElementoSvg("text", {
            x, y: y + 6, "text-anchor": "middle",
            fill: atual ? "#232b25" : "#ffffff", "font-size": 18,
        });
        letra.textContent = no.letra === " " ? "␣" : no.letra;

        const chave = criarElementoSvg("text", {
            x, y: y + 43, "text-anchor": "middle",
            fill: "#253c31", "font-size": 13, "font-family": "monospace",
        });
        chave.textContent = no.chave;
        svgArvore.append(letra, chave);
    }

    centralizarArvore();
}

function ajustarZoom(fator) {
    zoomArvore = Math.max(0.5, Math.min(64, zoomArvore * fator));
    atualizarVisaoArvore();
}

porId("zoom-mais").onclick = () => ajustarZoom(1.5);
porId("zoom-menos").onclick = () => ajustarZoom(1 / 1.5);
porId("centralizar").onclick = centralizarArvore;

svgArvore.style.touchAction = "none";
svgArvore.addEventListener("pointerdown", (evento) => {
    const matriz = svgArvore.getScreenCTM();
    if (!matriz || evento.button !== 0) return;

    arrasteArvore = {
        x: evento.clientX, y: evento.clientY,
        centroX, centroY, escala: matriz.a,
    };
    svgArvore.setPointerCapture(evento.pointerId);
});

svgArvore.addEventListener("pointermove", (evento) => {
    if (!arrasteArvore) return;
    centroX = arrasteArvore.centroX - (evento.clientX - arrasteArvore.x) / arrasteArvore.escala;
    centroY = arrasteArvore.centroY - (evento.clientY - arrasteArvore.y) / arrasteArvore.escala;
    atualizarVisaoArvore();
});

svgArvore.addEventListener("lostpointercapture", () => {
    arrasteArvore = null;
});

let simulacaoAtual = null;
let indicePasso = 0;
let temporizador = null;

function pausarSimulacao() {
    clearInterval(temporizador);
    temporizador = null;
    porId("automatico").textContent = "Automático";
    porId("automatico").setAttribute("aria-pressed", "false");
}

function exibirPasso() {
    const passos = simulacaoAtual.passos;
    const passo = passos[indicePasso];
    const ultimo = indicePasso === passos.length - 1;

    if (ultimo) pausarSimulacao();

    porId("passo-atual").textContent = `Passo ${indicePasso + 1} de ${passos.length}`;
    porId("anterior").disabled = indicePasso === 0;
    porId("proximo").disabled = ultimo;
    porId("automatico").disabled = ultimo;
    porId("reiniciar").disabled = false;

    desenharArvore(passo);
    porId("percurso-em").textContent = passo.em.join(" · ");
    porId("percurso-pre").textContent = passo.pre.join(" · ");

    const faixa = porId("faixa-caracteres");
    faixa.replaceChildren();

    passos.forEach((item, i) => {
        const caixa = document.createElement("span");
        caixa.textContent = item.letra === " " ? "␣" : item.letra;
        caixa.className = "caractere";
        if (i < indicePasso) caixa.classList.add("processado");
        if (i === indicePasso) {
            caixa.classList.add("atual");
            caixa.setAttribute("aria-current", "step");
        }
        faixa.append(caixa);
    });

    const sinal = simulacaoAtual.modo === "cifrar" ? "+" : "−";
    const letra = passo.letra === " " ? "␣" : passo.letra;
    const linhas = [
        ["Caractere e código", `${letra} · ${passo.codigo_original}`],
        ["K_pre", passo.k_pre],
        ["K_pos", passo.k_pos],
        ["Deslocamento", `(${passo.k_pre} + ${passo.k_pos}) mod 256 = ${passo.shift}`],
        ["Código resultante", `(${passo.codigo_original} ${sinal} ${passo.shift}) mod 1114112 = ${passo.codigo}`],
        ["Rotações", passo.rotacoes.join(", ") || "Nenhuma"],
    ];

    const calculo = porId("calculo-passo");
    calculo.replaceChildren();

    for (const [nome, valor] of linhas) {
        const termo = document.createElement("dt");
        const descricao = document.createElement("dd");
        termo.textContent = nome;
        descricao.textContent = valor;
        calculo.append(termo, descricao);
    }

    if (ultimo) {
        mostrarResultado(simulacaoAtual);
    } else {
        porId("tipo-resultado").textContent = "";
        porId("resultado").textContent = "Resultado disponível no último passo.";
        porId("acoes-resultado").hidden = true;
    }
}

aoClicar("simular", async () => {
    pausarSimulacao();
    const registro = await chamarApi("/simular", "POST", dadosMensagem());
    pausarSimulacao();
    simulacaoAtual = registro;
    indicePasso = 0;
    exibirPasso();
    document.dispatchEvent(new Event("historico-atualizado"));
});

porId("anterior").onclick = () => {
    pausarSimulacao();
    if (indicePasso > 0) indicePasso--;
    exibirPasso();
};

porId("proximo").onclick = () => {
    pausarSimulacao();
    if (indicePasso < simulacaoAtual.passos.length - 1) indicePasso++;
    exibirPasso();
};

porId("reiniciar").onclick = () => {
    pausarSimulacao();
    indicePasso = 0;
    exibirPasso();
};

porId("automatico").onclick = () => {
    if (temporizador !== null) {
        pausarSimulacao();
        return;
    }

    porId("automatico").textContent = "Pausar";
    porId("automatico").setAttribute("aria-pressed", "true");
    temporizador = setInterval(() => {
        indicePasso++;
        exibirPasso();
    }, 700);
};

function montarTabela(id, colunas, linhas, mensagemVazia) {
    const destino = porId(id);
    destino.replaceChildren();

    if (linhas.length === 0) {
        destino.textContent = mensagemVazia;
        return;
    }

    const tabela = document.createElement("table");
    const cabecalho = tabela.createTHead().insertRow();

    for (const nome of colunas) {
        const coluna = document.createElement("th");
        coluna.scope = "col";
        coluna.textContent = nome;
        cabecalho.append(coluna);
    }

    const corpo = tabela.createTBody();

    for (const valores of linhas) {
        const linha = corpo.insertRow();
        for (const valor of valores) {
            const celula = linha.insertCell();
            if (valor instanceof Node) {
                celula.append(valor);
            } else {
                celula.textContent = valor;
            }
        }
    }

    destino.append(tabela);
}

function mostrarErroPainel(erro) {
    porId("aviso").textContent = erro.message;
}

async function atualizarFila() {
    const { fila } = await chamarApi("/fila");
    const vazia = fila.length === 0;

    porId("resumo-fila").textContent = vazia
        ? "Nenhuma mensagem na fila."
        : `Mensagens pendentes: ${fila.length}`;

    porId("processar-proxima").disabled = vazia;
    porId("processar-todas").disabled = vazia;

    const linhas = fila.map((item, indice) => [
        indice, item.prioridade, item.chegada, item.filial, item.modo, item.texto,
    ]);

    montarTabela(
        "vetor-fila",
        ["Posição no heap", "Prioridade", "Chegada", "Filial", "Modo", "Entrada"],
        linhas,
        ""
    );
}

async function atualizarFiliais() {
    const { filiais, posicoes } = await chamarApi("/filiais");
    const seletor = porId("filial");
    const anterior = seletor.value;

    seletor.replaceChildren();
    for (const filial of filiais) {
        seletor.add(new Option(`${filial.codigo} · ${filial.nome}`, filial.codigo));
    }
    seletor.value = filiais.some(f => f.codigo === anterior) ? anterior : "MATRIZ";

    const linhas = posicoes.map(({ posicao, estado, filial }) => {
        let acao = "—";

        if (filial && filial.codigo !== "MATRIZ") {
            const botao = document.createElement("button");
            botao.type = "button";
            botao.textContent = "Remover";
            botao.setAttribute("aria-label", `Remover filial ${filial.codigo}`);

            botao.onclick = async () => {
                botao.disabled = true;
                try {
                    await chamarApi(`/filiais/${encodeURIComponent(filial.codigo)}`, "DELETE");
                    await atualizarFiliais();
                    porId("aviso").textContent = `Filial ${filial.codigo} removida.`;
                } catch (erro) {
                    mostrarErroPainel(erro);
                    botao.disabled = false;
                }
            };

            acao = botao;
        }

        return [
            posicao, estado, filial?.codigo ?? "—",
            filial?.nome ?? "—", filial?.seed ?? "—", acao,
        ];
    });

    montarTabela(
        "tabela-filiais",
        ["Posição", "Estado", "Código", "Nome", "Seed", "Ação"],
        linhas,
        ""
    );
}

porId("form-filial").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const formulario = evento.currentTarget;

    try {
        await chamarApi("/filiais", "POST", {
            codigo: porId("codigo-filial").value,
            nome: porId("nome-filial").value,
            seed: Number(porId("seed-filial").value),
        });
        await atualizarFiliais();
        formulario.reset();
        porId("aviso").textContent = "Filial salva.";
    } catch (erro) {
        mostrarErroPainel(erro);
    }
});

async function atualizarHistorico() {
    const parametros = new URLSearchParams();
    const inicio = porId("id-inicial").value;
    const fim = porId("id-final").value;

    if (inicio) parametros.set("de", inicio);
    if (fim) parametros.set("ate", fim);

    const { registros } = await chamarApi(`/historico?${parametros}`);
    const linhas = registros.map(registro => {
        const botao = document.createElement("button");
        botao.type = "button";
        botao.textContent = "Ver resultado";
        botao.onclick = () => {
            pausarSimulacao();
            mostrarResultado(registro);
            porId("painel-resultado").scrollIntoView({ block: "center" });
        };

        return [
            registro.id,
            new Date(registro.data_hora).toLocaleString("pt-BR"),
            registro.filial,
            registro.modo,
            botao,
        ];
    });

    montarTabela(
        "lista-historico",
        ["ID", "Data e hora", "Filial", "Modo", "Resultado"],
        linhas,
        "Nenhuma operação encontrada neste intervalo."
    );
}

porId("filtro-historico").addEventListener("submit", (evento) => {
    evento.preventDefault();
    atualizarHistorico().catch(mostrarErroPainel);
});

async function processarDaFila(todas) {
    const proxima = porId("processar-proxima");
    const lote = porId("processar-todas");
    proxima.disabled = true;
    lote.disabled = true;

    try {
        const rota = todas ? "/fila/processar?todos=1" : "/fila/processar";
        const { registros } = await chamarApi(rota, "POST");

        pausarSimulacao();
        mostrarResultado(registros[registros.length - 1]);
        porId("aviso").textContent = `Mensagens processadas: ${registros.length}.`;
        await atualizarHistorico();
    } catch (erro) {
        mostrarErroPainel(erro);
    } finally {
        await atualizarFila().catch(mostrarErroPainel);
    }
}

porId("processar-proxima").onclick = () => processarDaFila(false);
porId("processar-todas").onclick = () => processarDaFila(true);

document.addEventListener("fila-atualizada", () => {
    atualizarFila().catch(mostrarErroPainel);
});

document.addEventListener("historico-atualizado", () => {
    atualizarHistorico().catch(mostrarErroPainel);
});

Promise.all([
    atualizarFila(),
    atualizarFiliais(),
    atualizarHistorico(),
]).catch(mostrarErroPainel);
