
import os
import sqlite3
from pathlib import Path


def obter_pasta_dados():

    # Diretório privado fornecido pelo Flet
    pasta_dados = os.environ.get("FLET_APP_STORAGE_DATA")

    if pasta_dados:
        pasta = Path(pasta_dados)

    else:
        # Local alternativo durante execução direta no Ubuntu
        pasta = (
            Path.home()
            / ".local"
            / "share"
            / "reprodutor-musical"
        )

    pasta.mkdir(parents=True, exist_ok=True)

    return pasta


def conectar():

    # Caminho do banco de dados
    caminho_banco = obter_pasta_dados() / "biblioteca.db"

    conexao = sqlite3.connect(caminho_banco)

    # Permite acessar os resultados pelo nome das colunas
    conexao.row_factory = sqlite3.Row

    return conexao


def criar_tabela():

    conexao = conectar()

    try:

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS musicas (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                nome TEXT NOT NULL,

                caminho TEXT NOT NULL UNIQUE,

                data_importacao TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP

            )
        """)

        conexao.commit()

    finally:
        conexao.close()
