from celery import Celery

from banco import salvar
from servicos import SERVICOS
from sonda import medir

fila = Celery("sentinela", broker="redis://redis:6379/0")
fila.conf.beat_schedule = {
    nome: {"task": "verificar", "schedule": 30, "args": [nome], "options": {"expires": 28}}
    for nome in SERVICOS
}


@fila.task(name="verificar")
def verificar(nome):
    _, url = SERVICOS[nome]
    salvar(nome, *medir(url))
