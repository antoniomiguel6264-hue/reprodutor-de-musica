
from database.conexao import conectar


def cadastrar_musica(nome, caminho):

    conexao = conectar()

    try:
        conexao.execute(
            """
            INSERT OR IGNORE INTO musicas (nome, caminho)
            VALUES (?, ?)
            """,
            (nome, caminho)
        )

        conexao.commit()

    finally:
        conexao.close()


def listar_musicas():

    conexao = conectar()

    try:
        resultado = conexao.execute(
            """
            SELECT id, nome, caminho, data_importacao
            FROM musicas
            ORDER BY nome COLLATE NOCASE
            """
        ).fetchall()

        return [dict(musica) for musica in resultado]

    finally:
        conexao.close()
