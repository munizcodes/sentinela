import time
from datetime import datetime, timezone
from statistics import median

from flask import Flask, jsonify, render_template

from banco import recentes
from servicos import SERVICOS

app = Flask(__name__)


def resumo(chave, linhas):
    ultimo = linhas[0] if linhas else None
    sucessos = sum(item["estado"] == "ok" for item in linhas)
    antigo = ultimo and (datetime.now(timezone.utc) - ultimo["instante"]).total_seconds() > 90
    estado = "aguardando" if not ultimo else "atrasado" if antigo else ultimo["estado"]
    return dict(id=chave, nome=SERVICOS[chave][0], estado=estado,
                sucesso=round(100 * sucessos / len(linhas), 1) if linhas else None,
                mediana=median(r["ms"] for r in linhas) if linhas else None,
                amostras=linhas)


@app.get("/saude")
def saude():
    return {"status": "ok"}


@app.get("/demo/catalogo")
def catalogo():
    # Uma janela de 30 segundos a cada dois minutos simula manutenção.
    falha = int(time.time() // 30) % 4 == 0
    return {"simulacao": True}, 503 if falha else 200


@app.get("/api/servicos")
def listar():
    return jsonify([resumo(k, recentes(k)) for k in SERVICOS])


@app.get("/api/servicos/<chave>")
def consultar(chave):
    if chave not in SERVICOS:
        return {"erro": "Serviço não encontrado"}, 404
    return resumo(chave, recentes(chave))


@app.get("/")
def painel():
    return render_template("index.html", itens=[resumo(k, recentes(k)) for k in SERVICOS])
