import itertools
import socket
from protocol import (
    REQUEST, REPLY, SOMA, SUBTRACAO, MULTIPLICACAO, DIVISAO,
    RemoteRef, create_message, encode_message, receive_message,
    marshal, unmarshal
)

SERVER = RemoteRef("127.0.0.1", 5000)
TIMEOUT = 5

# Sequência crescente de identificadores de requisição
request_ids = itertools.count(1)


def do_operation(server, operation_id, arguments):
    """
    Invoca uma operação no servidor remoto (doOperation, Figura 5.3).

    O que faz: envia a requisição, espera a resposta e devolve o resultado
    como vetor de bytes.
    Como faz: gera um novo requestId, abre uma conexão TCP com o servidor
    indicado, envia a mensagem e fica bloqueado até a resposta chegar ou o
    tempo limite (TIMEOUT) acabar. Antes de devolver, confere se a mensagem
    é um REPLY com o mesmo requestId.

    Raises:
        OSError: servidor indisponível ou tempo limite esgotado.
        ConnectionError: conexão fechada sem resposta.
        ValueError: a resposta não corresponde à requisição.
    """
    request_id = next(request_ids)

    request = create_message(
        REQUEST, request_id, server, operation_id, arguments
    )

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.settimeout(TIMEOUT)
        client.connect((server.host, server.port))
        client.sendall(encode_message(request))

        reply = receive_message(client)

    if reply is None:
        raise ConnectionError("Servidor encerrou a conexão.")

    if reply["messageType"] != REPLY or reply["requestId"] != request_id:
        raise ValueError("A resposta não corresponde à requisição.")

    return reply["arguments"].encode("utf-8")


def main():
    """
    Interface de texto do cliente.

    O que faz: mostra o menu, lê os números e exibe o resultado.
    Como faz: repete até o usuário digitar 0; empacota os dois números com
    marshal, chama do_operation e desempacota a resposta com unmarshal.
    """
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
            "1": SOMA,
            "2": SUBTRACAO,
            "3": MULTIPLICACAO,
            "4": DIVISAO
        }

        if option not in operations:
            print("Opção inválida.")
            continue

        try:
            number1 = float(input("Digite o primeiro número: "))
            number2 = float(input("Digite o segundo número: "))

            result = do_operation(
                SERVER,
                operations[option],
                marshal([number1, number2])
            )
            reply = unmarshal(result)

            if reply["error"]:
                print(f"Erro: {reply['error']}")
            else:
                print(f"Resultado: {reply['result']}")

        except (ValueError, ConnectionError, OSError) as error:
            print(f"Falha na operação: {error}")


if __name__ == "__main__":
    main()