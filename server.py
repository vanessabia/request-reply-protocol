import socket
import threading
from protocol import (
    REQUEST, REPLY, SOMA, SUBTRACAO, MULTIPLICACAO, DIVISAO,
    RemoteRef, create_message, encode_message, receive_message,
    marshal, unmarshal
)

HOST = "127.0.0.1"
PORT = 5000


def execute_operation(operation_id, arguments):
    """
    Executa a operação pedida pelo cliente.

    O que faz: calcula soma, subtração, multiplicação ou divisão.
    Como faz: desempacota o vetor de bytes em dois números e escolhe o
    cálculo pelo operationId. Gera ValueError para divisão por zero ou
    operação desconhecida.
    """
    first, second = unmarshal(arguments)

    if operation_id == SOMA:
        return first + second

    elif operation_id == SUBTRACAO:
        return first - second

    elif operation_id == MULTIPLICACAO:
        return first * second

    elif operation_id == DIVISAO:
        if second == 0:
            raise ValueError("Não é possível dividir por zero.")

        return first / second

    else:
        raise ValueError("Operação não reconhecida.")


def get_request(connection):
    """
    Lê uma requisição do cliente (getRequest, Figura 5.3).

    Como faz: usa receive_message no socket da conexão aceita. Devolve None
    se o cliente fechar a conexão antes de enviar a mensagem completa.
    """
    return receive_message(connection)


def send_reply(connection, reply):
    """
    Envia a resposta ao cliente (sendReply, Figura 5.3).

    Como faz: codifica a mensagem e a envia com sendall. Com TCP, o socket
    da conexão já identifica o endereço e a porta do cliente.
    """
    connection.sendall(encode_message(reply))


def handle_client(connection, address):
    """
    Atende um cliente, do recebimento da requisição ao envio da resposta.

    O que faz: valida a requisição, executa a operação e responde.
    Como faz: roda em uma thread própria, com tempo limite de 10 segundos.
    A resposta repete o requestId e o operationId da requisição. Erros da
    operação voltam para o cliente no campo "error"; a conexão é sempre
    fechada no final.
    """
    print(f"Cliente conectado: {address}")

    try:
        connection.settimeout(10)
        request = get_request(connection)

        if request is None:
            return

        if not isinstance(request, dict):
            raise ValueError("A requisição deve ser um objeto JSON.")

        print(f"Requisição recebida: {request}")

        request_id = request.get("requestId")
        operation_id = request.get("operationId")

        try:
            if request.get("messageType") != REQUEST:
                raise ValueError("Tipo de mensagem inválido.")

            arguments = request.get("arguments")

            if not isinstance(arguments, str):
                raise ValueError("Argumentos inválidos.")

            result = execute_operation(
                operation_id,
                arguments.encode("utf-8")
            )

            outcome = {"result": result, "error": None}

        except (ValueError, TypeError, OverflowError) as error:
            outcome = {"result": None, "error": str(error)}

        reply = create_message(
            REPLY,
            request_id,
            RemoteRef(HOST, PORT),
            operation_id,
            marshal(outcome)
        )

        send_reply(connection, reply)

        print(f"Resposta enviada: {reply}")

    except (ConnectionError, OSError, ValueError) as error:
        print(f"Erro na comunicação: {error}")

    finally:
        connection.close()
        print(f"Conexão encerrada: {address}")


def start_server():
    """
    Inicializa o servidor TCP e aguarda clientes.

    Como faz: cria o socket, associa ao endereço e à porta, escuta conexões
    e inicia uma thread com handle_client para cada cliente aceito.
    """
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server.bind((HOST, PORT))
    server.listen()

    print(f"Servidor aguardando conexões em {HOST}:{PORT}...")

    try:
        while True:
            connection, address = server.accept()
            threading.Thread(
                target=handle_client,
                args=(connection, address),
                daemon=True
            ).start()

    except KeyboardInterrupt:
        print("\nServidor encerrado.")

    finally:
        server.close()


if __name__ == "__main__":
    start_server()