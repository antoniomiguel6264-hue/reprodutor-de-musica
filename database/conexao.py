
import os
import sqlite3
from pathlib import Path


def obter_pasta_dados():

    # Diretório privado fornecido pelo Flet
    pasta_dados = os.environ.get("FLET_APP_STORAGE_DATA")

    if pasta_dados:
        pasta = Path(pasta_dados)

    else:
        # Local alternativo durante execução no Ubuntu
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

    # Permite acessar resultados pelo nome das colunas
    conexao.row_factory = sqlite3.Row

    # Ativar chaves estrangeiras
    conexao.execute("PRAGMA foreign_keys = ON")

    return conexao


def criar_tabela():

    conexao = conectar()

    try:

        # Tabela de músicas
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS musicas (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                nome TEXT NOT NULL,

                caminho TEXT NOT NULL UNIQUE,

                data_importacao TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP

            )
        """)

        # Tabela de playlists
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS playlists (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                nome TEXT NOT NULL,

                data_criacao TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP

            )
        """)

        # Relacionamento entre playlists e músicas
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS playlist_musicas (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                playlist_id INTEGER NOT NULL,

                musica_id INTEGER NOT NULL,

                posicao INTEGER NOT NULL,

                FOREIGN KEY (playlist_id)
                    REFERENCES playlists(id)
                    ON DELETE CASCADE,

                FOREIGN KEY (musica_id)
                    REFERENCES musicas(id)
                    ON DELETE CASCADE,

                UNIQUE (playlist_id, musica_id),

                UNIQUE (playlist_id, posicao)

            )
        """)

        conexao.commit()

    finally:

        conexao.close()
