
import socket
import threading
from protocol import create_reply, decode_message, encode_message

HOST = "127.0.0.1"
PORT = 5000


def execute_operation(operation, arguments):
    """
    Executa a operação solicitada pelo cliente.
    """

    if operation == "soma":
        return arguments[0] + arguments[1]

    elif operation == "subtracao":
        return arguments[0] - arguments[1]

    elif operation == "multiplicacao":
        return arguments[0] * arguments[1]

    elif operation == "divisao":
        if arguments[1] == 0:
            raise ValueError("Não é possível dividir por zero.")

        return arguments[0] / arguments[1]

    else:
        raise ValueError("Operação não reconhecida.")


def get_request(connection):
    """
    Recebe uma requisição enviada pelo cliente.
    """
    data = b""

    while not data.endswith(b"\n"):
        part = connection.recv(1024)

        if not part:
            return None

        data += part

    return decode_message(data.strip())


def send_reply(connection, reply):
    """
    Envia a resposta do servidor ao cliente.
    """
    connection.sendall(encode_message(reply))


def handle_client(connection, address):
    """
    Recebe a requisição, executa a operação
    e envia a resposta correspondente.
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

        try:
            if request.get("messageType") != "REQUEST":
                raise ValueError("Tipo de mensagem inválido.")

            result = execute_operation(
                request["operation"],
                request["arguments"]
            )

            reply = create_reply(request_id, result=result)

        except (ValueError, KeyError, IndexError, TypeError) as error:
            reply = create_reply(request_id, error=str(error))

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
