"""Uma requisição por amostra, sem seguir redirecionamentos."""
from time import perf_counter

import requests


def medir(url):
    inicio = perf_counter()
    try:
        # Medimos até os cabeçalhos para não depender do tamanho do arquivo.
        with requests.get(url, timeout=5, stream=True, allow_redirects=False) as resposta:
            codigo = resposta.status_code
            estado = "ok" if 200 <= codigo < 400 else "erro"
    except requests.Timeout:
        codigo, estado = None, "timeout"
    except requests.RequestException:
        codigo, estado = None, "conexao"

    ms = round((perf_counter() - inicio) * 1000, 1)
    return codigo, estado, ms
