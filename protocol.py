"""
Formato das mensagens do protocolo Request-Reply (Coulouris, Figura 5.4).
"""

import json
from dataclasses import dataclass

# Valores do campo messageType
REQUEST = 0
REPLY = 1

# Valores do campo operationId
SOMA = 1
SUBTRACAO = 2
MULTIPLICACAO = 3
DIVISAO = 4


@dataclass
class RemoteRef:
    """
    Referência para o servidor remoto: guarda o endereço (host) e a porta.
    """
    host: str
    port: int


def create_message(message_type, request_id, remote_reference,
                   operation_id, arguments):
    """
    Monta uma mensagem de requisição ou de resposta.

    O que faz: reúne os cinco campos da Figura 5.4 em um dicionário.
    Como faz: converte o RemoteRef em um dicionário com host e porta e
    converte o vetor de bytes em texto UTF-8, pois o JSON não aceita bytes.

    Args:
        message_type: REQUEST (0) ou REPLY (1).
        request_id: número que liga a resposta à requisição.
        remote_reference: RemoteRef do servidor.
        operation_id: número da operação.
        arguments: bytes com os argumentos (ou o resultado, na resposta).
    """
    return {
        "messageType": message_type,
        "requestId": request_id,
        "remoteReference": {
            "host": remote_reference.host,
            "port": remote_reference.port
        },
        "operationId": operation_id,
        "arguments": arguments.decode("utf-8")
    }


def marshal(data):
    """
    Empacota dados em um vetor de bytes.

    Como faz: transforma o dado em texto JSON e codifica em UTF-8.
    """
    return json.dumps(data).encode("utf-8")


def unmarshal(data):
    """
    Desempacota um vetor de bytes.

    Como faz: decodifica o UTF-8 e interpreta o texto como JSON.
    """
    return json.loads(data.decode("utf-8"))


def encode_message(message):
    """
    Prepara uma mensagem para envio pela rede.

    Como faz: empacota a mensagem e acrescenta uma quebra de linha, que
    marca o fim da mensagem no fluxo TCP.
    """
    return marshal(message) + b"\n"


def receive_message(connection):
    """
    Recebe uma mensagem completa de um socket.

    Como faz: lê blocos de 1024 bytes até encontrar a quebra de linha e
    então desempacota o conteúdo. Devolve None se a conexão for fechada
    antes do fim da mensagem.
    """
    data = b""

    while not data.endswith(b"\n"):
        part = connection.recv(1024)

        if not part:
            return None

        data += part

    return unmarshal(data.strip())
