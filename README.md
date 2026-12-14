# Implementação do Protocolo Request-Reply com Sockets TCP

## 1. Sobre o projeto

Este projeto apresenta uma implementação do protocolo **Request-Reply**, utilizando a linguagem Python e sockets TCP para realizar a comunicação entre processos em uma arquitetura cliente-servidor.

A implementação foi desenvolvida como atividade prática da disciplina, tendo como referência os conceitos apresentados no capítulo 5, especialmente a seção 5.2, do livro *Distributed Systems: Concepts and Design*, de George Coulouris e outros autores.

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
| `protocol.py` | Criar, codificar e decodificar as mensagens do protocolo. |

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

As mensagens são representadas em formato JSON.

**Exemplo de requisição:**

```json
{
    "messageType": "REQUEST",
    "requestId": 1,
    "operation": "soma",
    "arguments": [10.0, 5.0]
}
```

**Exemplo de resposta:**

```json
{
    "messageType": "REPLY",
    "requestId": 1,
    "result": 15.0,
    "error": null
}
```

Quando ocorre um erro, o campo `error` contém a descrição do problema e o campo `result` recebe o valor `null`.

## 5. Descrição dos métodos

### 5.1. Arquivo `protocol.py`

Responsável pela criação e conversão das mensagens utilizadas na comunicação.

**`create_request(request_id, operation, arguments)`**

Cria uma mensagem de requisição contendo o tipo da mensagem, o identificador da requisição, a operação desejada e seus argumentos.

**`create_reply(request_id, result=None, error=None)`**

Cria uma mensagem de resposta associada à requisição recebida. Pode conter o resultado da operação ou uma descrição de erro.

**`encode_message(message)`**

Converte um dicionário Python em uma mensagem JSON codificada em UTF-8. Também adiciona o caractere de nova linha para delimitar o final da mensagem transmitida.

**`decode_message(message)`**

Decodifica os bytes recebidos e converte a mensagem JSON novamente em um dicionário Python.

### 5.2. Arquivo `server.py`

Responsável pelo funcionamento do servidor e pelo processamento das requisições.

**`execute_operation(operation, arguments)`**

Identifica a operação solicitada e executa o cálculo correspondente. Caso a operação seja inválida ou ocorra uma divisão por zero, gera uma mensagem de erro.

**`get_request(connection)`**

Recebe os dados enviados pelo cliente através do socket, identifica o final da mensagem e realiza sua decodificação.

**`send_reply(connection, reply)`**

Codifica a mensagem de resposta e a transmite ao cliente utilizando o método `sendall()`.

**`handle_client(connection, address)`**

Coordena o atendimento de um cliente: recebe a requisição, valida o tipo da mensagem, executa a operação, constrói a resposta e encerra a conexão.

**`start_server()`**

Inicializa o socket TCP, configura o endereço e a porta de comunicação, aguarda conexões e direciona cada conexão recebida para o processamento.

### 5.3. Arquivo `client.py`

Responsável pela interação com o usuário e pela comunicação com o servidor.

**`do_operation(operation, arguments)`**

Cria a requisição, estabelece a conexão TCP com o servidor, envia a mensagem, aguarda a resposta e realiza sua decodificação.

**`main()`**

Apresenta o menu de operações, recebe os valores informados pelo usuário, solicita a execução ao servidor e exibe o resultado ou a mensagem de erro.

## 6. Tecnologias utilizadas

- **Python 3:** linguagem utilizada para desenvolver a aplicação.
- **Socket:** biblioteca nativa do Python utilizada para comunicação entre processos.
- **TCP:** protocolo de transporte responsável pela transmissão confiável e ordenada dos dados.
- **JSON:** formato utilizado para estruturar as mensagens.
- **Git e GitHub:** ferramentas utilizadas para versionamento e publicação


## 7. Como testar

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