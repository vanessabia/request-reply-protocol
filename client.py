
import socket
from protocol import create_request, decode_message, encode_message

HOST = "127.0.0.1"
PORT = 5000


def do_operation(operation, arguments):
    """
    Envia uma requisição ao servidor e aguarda a resposta.
    """
    request_id = 1

    request = create_request(
        request_id,
        operation,
        arguments
    )

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((HOST, PORT))

        # Envia a requisição
        client.sendall(encode_message(request))

        # Aguarda a resposta
        data = b""

        while not data.endswith(b"\n"):
            part = client.recv(1024)

            if not part:
                raise ConnectionError("Servidor encerrou a conexão.")

            data += part

        reply = decode_message(data.strip())

    return reply


def main():
    print("=== CLIENTE REQUEST-REPLY ===")

    while True:
        print("\nOperações disponíveis:")
        print("1 - Soma")
        print("2 - Subtração")
        print("3 - Multiplicação")
        print("4 - Divisão")
        print("0 - Sair")

        option = input("\nEscolha uma operação: ")

        if option == "0":
            print("Cliente encerrado.")
            break

        operations = {
            "1": "soma",
            "2": "subtracao",
            "3": "multiplicacao",
            "4": "divisao"
        }

        if option not in operations:
            print("Opção inválida.")
            continue

        try:
            number1 = float(input("Digite o primeiro número: "))
            number2 = float(input("Digite o segundo número: "))

            reply = do_operation(
                operations[option],
                [number1, number2]
            )

            if reply["error"]:
                print(f"Erro: {reply['error']}")
            else:
                print(f"Resultado: {reply['result']}")

        except (ValueError, ConnectionError, OSError) as error:
            print(f"Falha na operação: {error}")


if __name__ == "__main__":
    main()
