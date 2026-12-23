import os
from contextlib import closing

import psycopg2
from psycopg2.extras import RealDictCursor


def conectar():
    return psycopg2.connect(host="db", user="sentinela", dbname="sentinela",
                            password=os.environ["POSTGRES_PASSWORD"], connect_timeout=3)


def preparar():
    with closing(conectar()) as db, db, db.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS amostras (
                id BIGSERIAL PRIMARY KEY,
                servico TEXT NOT NULL,
                instante TIMESTAMPTZ DEFAULT now() NOT NULL,
                codigo INTEGER,
                estado TEXT NOT NULL,
                ms DOUBLE PRECISION NOT NULL
            );
            CREATE INDEX IF NOT EXISTS por_servico ON amostras (servico, id DESC);
        """)


def salvar(servico, codigo, estado, ms):
    with closing(conectar()) as db, db, db.cursor() as cur:
        cur.execute("INSERT INTO amostras (servico,codigo,estado,ms) VALUES (%s,%s,%s,%s)",
                    (servico, codigo, estado, ms))
        cur.execute("DELETE FROM amostras WHERE instante < now() - interval '7 days'")


def recentes(servico):
    with closing(conectar()) as db, db.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("""SELECT instante, codigo, estado, ms FROM amostras
                       WHERE servico = %s ORDER BY id DESC LIMIT 30""", (servico,))
        return cur.fetchall()
