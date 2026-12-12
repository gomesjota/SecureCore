# SecureCore Enterprise

Projeto da disciplina Estrutura de Dados Avançados do curso de Engenharia de Software da Universidade de Vassouras, campus Maricá.
O SecureCore é uma aplicação em Python e Flask que simula troca de mensagens cifradas entre filiais. Durante a simulação, é possível acompanhar a montagem da árvore AVL,
as rotações e o cálculo efetuado a cada caractere. A aplicação também tem uma fila de prioridade, um cadastro de filiais e um histórico de operações.

## Como executar

É necessário ter Python 3.11 ou superior. Abra um terminal na pasta que contém o arquivo `run.py` e execute:

```bash
python -m pip install -r requirements.txt
python run.py
```

Com o servidor em execução, abra `http://127.0.0.1:5000` no navegador. Para encerrar, pressione `Ctrl+C` no terminal.

## Exemplo de uso

1. Selecione **Cifrar**, selecione a filial **MATRIZ** e digite `AVL!`.
2. Clique em **Simular passo a passo. No terceiro passo, a inserção da chave 2088 provoca a rotação do caso RR. A chave 2057, associada a V, passa a ocupar a raiz.
3. Avance até o quarto passo. O resultado obtido deve ser `xLTCh8KccQ==`.
4. Selecione **Decifrar**, cole este resultado, selecione a filial MATRIZ e selecione **Execução instantânea. A mensagem decifrada será `AVL!`.

A MATRIZ começa com a seed “2026”. As demais filiais aceitam seeds inteiras de 1 a 10006. A mensagem pode ter até 100 caracteres.
Em decodificar, o limite é dado após a decifragem do Base64.

## Como a cifra funciona

Para cada posição i, partindo de zero, a aplicação inclui na AVL a chave (i * 31 + seed) mod 10007. Depois de todas as inclusões, percorre a árvore em pre-ordem e em pos-ordem.

O deslocamento de cada caractere é (pre[i] + pos[i]) mod 256. A cifragem soma o deslocamento com o código do caractere e faz módulo 1114112.
O texto resultante é convertido para UTF-8 e depois para Base64. Na decifragem, a aplicação recria a árvore com a mesma seed e subtrai o deslocamento.

A interface mostra a árvore parcial de cada passo. Os valores com que se calcularam os deslocamentos vêm dos percursos da árvore final.

## Estruturas de dados e complexidade

Na tabela, `n` representa a quantidade de elementos da estrutura e `k` representa a quantidade de registros devolvidos por uma consulta.

| Estrutura | Papel no sistema | Complexidade |
| --- | --- | --- |
| Árvore AVL | Gera as chaves da cifra. Armazena a altura de cada nó e corrige o balanceamento com rotações simples ou duplas. | Busca e inserção em O(log n). Consulta da altura armazenada em O(1). Percursos e validação em O(n). |
| Árvore rubro-negra | Indexa as operações pelo ID. A consulta por intervalo percorre apenas os ramos que podem conter resultados. | Busca e inserção em O(log n). Consulta por intervalo em O(log n + k). Listagem completa e validação em O(n). |
| Heap mínimo | Organiza as mensagens pendentes pela prioridade. Em caso de empate, a sequência de chegada determina qual mensagem sai primeiro. | Consulta ao topo em O(1). Inserção e remoção em O(log n). Construção por heapify e validação em O(n). |
| Tabela hash aberta | Guarda as filiais em um vetor. Usa hash próprio, sondagem linear e marcador de posição removida. A capacidade dobra quando uma inserção faria a carga ultrapassar 70%. | Busca, inserção e remoção em O(1) em média, com boa distribuição. Uma sondagem pode percorrer O(n) posições no pior caso. A expansão exige reinserir os cadastros ativos. |

Para uma mensagem com `n` caracteres, a execução instantânea da cifra leva O(n log n) em tempo e O(n) em espaço. Na simulação, a aplicação guarda uma cópia da árvore e dos percursos a cada passo. O conjunto dessas cópias ocupa O(n²) em espaço e leva O(n²) em tempo para ser produzido.

## Rotas da aplicação

| Método | Rota | O que faz |
| --- | --- | --- |
| GET | `/` | Abre a interface do SecureCore. |
| POST | `/api/processar` | Cifra ou decifra uma mensagem e grava o resultado no histórico. |
| POST | `/api/simular` | Grava a operação e devolve um passo por caractere, com a árvore parcial, as rotações e os cálculos. |
| GET | `/api/filiais` | Lista as filiais e mostra cada posição da tabela como vazia, ocupada ou removida. |
| POST | `/api/filiais` | Cadastra ou atualiza uma filial usando `codigo`, `nome` e `seed`. |
| GET | `/api/filiais/<codigo>` | Consulta uma filial pelo código. |
| DELETE | `/api/filiais/<codigo>` | Remove a filial. A MATRIZ é protegida contra remoção. |
| GET | `/api/fila` | Mostra o vetor do heap e a mensagem que está no topo. |
| POST | `/api/fila` | Enfileira uma mensagem com `texto`, `modo`, `filial` e `prioridade` de 1 a 5. |
| POST | `/api/fila/processar` | Processa a próxima mensagem. Com `?todos=1`, processa a fila inteira. |
| GET | `/api/historico` | Lista os registros em ordem de ID. Aceita os filtros opcionais `de` e `ate`, incluindo os limites. |
| GET | `/api/historico/<id>` | Busca uma operação pelo ID. |
| GET | `/api/historico/<id>/exportar` | Baixa o resultado com `?formato=txt` ou `?formato=bat`. |
| POST | `/api/importar` | Recebe um arquivo `.txt` ou `.bat` no campo `arquivo` de um formulário multipart e devolve o texto. |

Exemplo de corpo JSON para `POST /api/processar`:

```json
{
  "texto": "AVL!",
  "modo": "cifrar",
  "filial": "MATRIZ"
}
```

Na exportação em BAT, os caracteres especiais do Windows recebem escape. A importação lê o arquivo como texto e desfaz o escape.
A página permite também copiar o resultado ou partilhá-lo via WhatsApp ou e-mail com o tipo da operação e a data.

## Persistência

A aplicação armazena os dados em `instance/estado.json`. Reiniciando o servidor recupera a tabela de filiais, a fila, a sequência de chegada e o histórico.
Cada mensagem enfileirada guarda a seed usada quando a mensagem foi introduzida.

A gravação vai por um arquivo temporário antes de substituir o estado anterior. Como o estado inteiro é guardado a cada alteração,
essa operação tem custo proporcional ao volume de dados armazenado, mais o custo da operação na estrutura.

## Testes

Na raiz do projeto, execute:

```bash
python -m pytest -q
```

Os testes abrangem as quatro estruturas, o exemplo da cifra oficial, o cadastro de filiais, a exportação e importação em TXT e BAT e a recuperação da fila
e do histórico após reiniciar a aplicação. Os testes da API utilizam pastas temporárias para preservar os dados de cadastro durante a utilização normal.

## Referência

Enunciado *Prova — SecureCore em Flask (Estrutura de Dados Avançados)*, Prof. Dr. Márcio Alexandre Dias Garrido, Universidade de Vassouras, 2026. O desenvolvimento contou com assistência do OpenAI Codex na implementação, nos testes e na documentação.
