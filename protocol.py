
import json


def create_request(request_id, operation, arguments):
    """
    Cria uma mensagem de requisição do protocolo Request-Reply.

    Args:
        request_id: Identificador único da requisição.
        operation: Operação que o servidor deve executar.
        arguments: Argumentos necessários para a operação.

    Returns:
        Dicionário representando a requisição.
    """
    return {
        "messageType": "REQUEST",
        "requestId": request_id,
        "operation": operation,
        "arguments": arguments
    }


def create_reply(request_id, result=None, error=None):
    """
    Cria uma mensagem de resposta do servidor.

    Args:
        request_id: Identificador da requisição correspondente.
        result: Resultado da operação.
        error: Mensagem de erro, caso ocorra.

    Returns:
        Dicionário representando a resposta.
    """
    return {
        "messageType": "REPLY",
        "requestId": request_id,
        "result": result,
        "error": error
    }


def encode_message(message):
    """
    Converte uma mensagem em JSON para transmissão pela rede.
    """
    return (json.dumps(message) + "\n").encode("utf-8")


def decode_message(message):
    """
    Converte uma mensagem JSON recebida em bytes para dicionário.
    """
    return json.loads(message.decode("utf-8"))
