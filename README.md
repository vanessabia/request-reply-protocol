# Implementação do Protocolo Request-Reply com Sockets TCP

## 1. Sobre o projeto

Este projeto apresenta uma implementação do protocolo **Request-Reply**, utilizando a linguagem Python e sockets TCP para realizar a comunicação entre processos em uma arquitetura cliente-servidor.

A implementação foi desenvolvida como atividade prática da disciplina, tendo como referência os conceitos apresentados no capítulo 5, especialmente a seção 5.2, do livro *Sistemas Distribuídos: Conceitos e Projeto*, de George Coulouris e outros autores.

O sistema permite que um cliente solicite a execução de operações matemáticas a um servidor remoto. O servidor recebe a requisição, executa a operação solicitada e devolve uma resposta ao cliente.

As operações disponíveis são:

- Soma;
- Subtração;
- Multiplicação;
- Divisão.

O objetivo é demonstrar, na prática, o funcionamento do modelo de comunicação Request-Reply por meio de sockets.

## 2. Objetivos

- Compreender o funcionamento do modelo Request-Reply.
- Implementar a comunicação entre processos utilizando sockets.
- Aplicar o protocolo TCP para transmissão de mensagens.
- Desenvolver um cliente capaz de enviar requisições.
- Desenvolver um servidor capaz de receber, processar e responder às solicitações.
- Documentar os métodos e procedimentos necessários para executar e testar a aplicação.

## 3. Fundamentação teórica: Request-Reply

O modelo Request-Reply é um mecanismo de comunicação utilizado em sistemas distribuídos no qual um processo cliente envia uma requisição a outro processo, geralmente executado em um servidor, e aguarda uma resposta correspondente.

O funcionamento básico ocorre em três etapas:

1. **Request:** o cliente constrói e envia uma mensagem solicitando determinada operação.
2. **Processing:** o servidor recebe a requisição, interpreta seus dados e executa a operação solicitada.
3. **Reply:** o servidor envia uma mensagem contendo o resultado ou uma informação de erro.

Nesse modelo, o cliente permanece aguardando a resposta do servidor antes de continuar o processamento daquela solicitação.

Na implementação deste projeto, a comunicação é realizada utilizando TCP, que fornece um fluxo confiável e ordenado de bytes entre os processos. Para delimitar as mensagens, foi utilizado o caractere de nova linha (`\n`), permitindo identificar o final de cada mensagem JSON.

## 4. Arquitetura do sistema

O projeto utiliza uma arquitetura cliente-servidor composta por três módulos principais:

| Arquivo | Responsabilidade |
|---|---|
| `client.py` | Enviar requisições e receber respostas. |
| `server.py` | Receber requisições, executar operações e enviar respostas. |
| `protocol.py` | Montar, empacotar e receber as mensagens do protocolo. |

### Fluxo de comunicação

1. O cliente seleciona uma operação e informa os valores necessários.
2. O módulo de protocolo cria uma mensagem de requisição.
3. O cliente estabelece uma conexão TCP com o servidor.
4. A requisição é transmitida pela conexão.
5. O servidor recebe e interpreta a mensagem.
6. A operação solicitada é executada.
7. O servidor constrói uma mensagem de resposta.
8. A resposta é enviada ao cliente.
9. O cliente interpreta a mensagem e apresenta o resultado.

### Estrutura das mensagens

As mensagens seguem os campos da Figura 5.4 do livro e são transmitidas em JSON.

| Campo | Conteúdo |
|---|---|
| `messageType` | 0 para requisição (Request) e 1 para resposta (Reply) |
| `requestId` | Número crescente gerado pelo cliente, repetido na resposta |
| `remoteReference` | Endereço (`host`) e porta (`port`) do servidor |
| `operationId` | 1 = soma, 2 = subtração, 3 = multiplicação, 4 = divisão |
| `arguments` | Argumentos (na requisição) ou resultado (na resposta) |

O campo `arguments` leva o vetor de bytes convertido em texto UTF-8, pois o JSON não transporta bytes diretamente.

**Exemplo de requisição:**

```json
{
    "messageType": 0,
    "requestId": 1,
    "remoteReference": {"host": "127.0.0.1", "port": 5000},
    "operationId": 1,
    "arguments": "[10.0, 5.0]"
}
```

**Exemplo de resposta:**

```json
{
    "messageType": 1,
    "requestId": 1,
    "remoteReference": {"host": "127.0.0.1", "port": 5000},
    "operationId": 1,
    "arguments": "{\"result\": 15.0, \"error\": null}"
}
```

Quando ocorre um erro, `error` traz a descrição e `result` recebe `null`.

## 5. Descrição dos métodos

### 5.1. Arquivo `protocol.py`

Define o formato das mensagens, usado pelo cliente e pelo servidor.

**`RemoteRef(host, port)`**

Classe que representa a referência ao servidor remoto. É uma `dataclass` que guarda o endereço e a porta.

**`create_message(message_type, request_id, remote_reference, operation_id, arguments)`**

Monta uma requisição ou uma resposta. Reúne os cinco campos em um dicionário, converte o `RemoteRef` em `host` e `port` e converte os bytes de `arguments` em texto UTF-8.

**`marshal(data)`**

Empacota um dado em um vetor de bytes: transforma em texto JSON e codifica em UTF-8.

**`unmarshal(data)`**

Faz o inverso: decodifica o UTF-8 e interpreta o texto como JSON.

**`encode_message(message)`**

Prepara a mensagem para envio: empacota com `marshal` e acrescenta `\n`, que marca o fim da mensagem.

**`receive_message(connection)`**

Recebe uma mensagem completa: lê blocos de 1024 bytes até encontrar `\n` e desempacota o conteúdo. Devolve `None` se a conexão for fechada antes do fim.

### 5.2. Arquivo `server.py`

**`execute_operation(operation_id, arguments)`**

Desempacota os dois números, escolhe o cálculo pelo `operationId` e devolve o resultado. Gera `ValueError` para divisão por zero ou operação desconhecida.

**`get_request(connection)`**

Lê a requisição do socket usando `receive_message`.

**`send_reply(connection, reply)`**

Codifica a resposta com `encode_message` e a envia com `sendall()`.

**`handle_client(connection, address)`**

Atende um cliente: define um tempo limite de 10 segundos, recebe a requisição, confere se é um objeto JSON do tipo Request, executa a operação, monta a resposta com o mesmo `requestId` e envia. Erros da operação voltam no campo `error`; mensagens ilegíveis são descartadas. A conexão é sempre fechada no final.

**`start_server()`**

Cria o socket TCP, associa ao endereço e à porta, escuta conexões e inicia uma thread com `handle_client` para cada cliente, para que um não bloqueie os outros.

### 5.3. Arquivo `client.py`

**`do_operation(server, operation_id, arguments)`**

Gera um novo `requestId`, conecta ao servidor indicado pelo `RemoteRef`, envia a requisição e fica bloqueado até a resposta chegar ou passarem 5 segundos. Confere se a resposta é um Reply com o mesmo `requestId` e devolve o resultado em bytes.

**`main()`**

Mostra o menu, lê os números, empacota com `marshal`, chama `do_operation` e exibe o resultado ou o erro. Repete até o usuário digitar 0.

## 6. Relação com a seção 5.2 do livro

### As três primitivas

| No livro (Figura 5.3) | Neste projeto |
|---|---|
| `doOperation(RemoteRef s, int operationId, byte[] arguments)` | `do_operation(server, operation_id, arguments)` |
| `getRequest()` | `get_request(connection)` |
| `sendReply(byte[] reply, InetAddress clientHost, int clientPort)` | `send_reply(connection, reply)` |

`get_request` e `send_reply` recebem a conexão porque, no TCP, o socket da conexão já identifica o endereço e a porta do cliente. Além disso, `get_request` devolve a mensagem já desempacotada, em vez do vetor de bytes.

### Por que TCP

O livro descreve o protocolo com datagramas UDP, mas também apresenta o TCP como opção. Com TCP, a entrega é confiável e ordenada e o tamanho das mensagens não fica limitado a um datagrama. Por isso o projeto não implementa retransmissão, filtragem de duplicatas nem histórico de respostas.

### Falhas e limitações

- Se o servidor não responder em 5 segundos, o cliente informa a falha e não reenvia a requisição.
- Nesse caso o cliente não sabe se a operação foi executada, o que corresponde à semântica "talvez" (Figura 5.9).
- O `requestId` volta a 1 cada vez que o cliente é reiniciado.
- O endereço padrão é `127.0.0.1`, ou seja, cliente e servidor rodam na mesma máquina.

## 7. Tecnologias utilizadas

- **Python 3:** linguagem utilizada para desenvolver a aplicação.
- **socket:** biblioteca nativa usada para a comunicação entre processos.
- **threading:** biblioteca nativa usada para atender vários clientes.
- **TCP:** protocolo de transporte confiável e ordenado.
- **JSON:** formato usado para empacotar as mensagens.
- **Git e GitHub:** versionamento e publicação.

## 8. Como testar

**Requisito:** Python 3.7 ou superior (não usa bibliotecas externas).

1. Clone o repositório e entre na pasta:

```bash
git clone https://github.com/vanessabia/request-reply-protocol.git
cd request-reply-protocol
```

2. Em um terminal, inicie o servidor:

```bash
python server.py
```

3. Em outro terminal, na mesma pasta, inicie o cliente:

```bash
python client.py
```

4. Escolha uma operação no menu e informe os números:

| Opção | Valores | Saída esperada |
|---|---|---|
| 1 (soma) | 10 e 5 | Resultado: 15.0 |
| 2 (subtração) | 10 e 5 | Resultado: 5.0 |
| 3 (multiplicação) | 10 e 5 | Resultado: 50.0 |
| 4 (divisão) | 10 e 5 | Resultado: 2.0 |
| 4 (divisão) | 1 e 0 | Erro: Não é possível dividir por zero. |
| 9 | (nenhum) | Opção inválida. |

**Testando uma falha:** encerre o servidor com Ctrl+C e peça uma operação no cliente. Deve aparecer "Falha na operação", sem o programa fechar.

Para sair, digite 0 no cliente.