import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import requests

from app import app, resumo
from sonda import medir


class TestSonda(unittest.TestCase):
    @patch("sonda.requests.get")
    def test_classifica_http(self, get):
        for codigo, esperado in [(200, "ok"), (302, "ok"), (404, "erro"), (503, "erro")]:
            with self.subTest(codigo=codigo):
                get.return_value.__enter__.return_value.status_code = codigo
                status, estado, ms = medir("https://example.test")
                self.assertEqual((status, estado), (codigo, esperado))
                self.assertGreaterEqual(ms, 0)

    @patch("sonda.requests.get", side_effect=requests.Timeout)
    def test_timeout_nao_inventa_codigo_http(self, get):
        self.assertEqual(medir("https://example.test")[:2], (None, "timeout"))

    @patch("sonda.requests.get", side_effect=requests.ConnectionError)
    def test_falha_de_conexao(self, get):
        self.assertEqual(medir("https://example.test")[:2], (None, "conexao"))


class TestPainel(unittest.TestCase):
    def test_mediana_e_sucesso(self):
        agora = datetime.now(timezone.utc)
        dados = [dict(instante=agora, estado="ok", ms=5),
                 dict(instante=agora, estado="erro", ms=15)]
        item = resumo("saude", dados)
        self.assertEqual((item["mediana"], item["sucesso"]), (10, 50))

    def test_coleta_antiga_nao_parece_atual(self):
        antigo = datetime.now(timezone.utc) - timedelta(minutes=2)
        item = resumo("saude", [dict(instante=antigo, estado="ok", ms=1)])
        self.assertEqual(item["estado"], "atrasado")

    @patch("app.recentes", return_value=[])
    def test_primeiro_acesso_sem_medicoes(self, recentes):
        cliente = app.test_client()
        self.assertIn("Aguardando coleta", cliente.get("/").text)
        self.assertIsNone(cliente.get("/api/servicos/saude").json["sucesso"])

    def test_servico_desconhecido(self):
        self.assertEqual(app.test_client().get("/api/servicos/outro").status_code, 404)

    @patch("app.time.time")
    def test_simula_falha_e_recuperacao(self, relogio):
        for segundo, esperado in [(120, 503), (150, 200)]:
            relogio.return_value = segundo
            self.assertEqual(app.test_client().get("/demo/catalogo").status_code, esperado)
