
import os
import shutil
from pathlib import Path

from models.musica import cadastrar_musica


def obter_pasta_musicas():

    pasta_dados = os.environ.get("FLET_APP_STORAGE_DATA")

    if pasta_dados:
        pasta = Path(pasta_dados) / "musicas"
    else:
        pasta = (
            Path.home()
            / ".local"
            / "share"
            / "reprodutor-musical"
            / "musicas"
        )

    pasta.mkdir(parents=True, exist_ok=True)

    return pasta


def criar_destino(nome_arquivo, pasta_destino):

    nome = Path(nome_arquivo).name
    destino = pasta_destino / nome

    contador = 1

    while destino.exists():

        novo_nome = (
            f"{Path(nome).stem}_{contador}.mp3"
        )

        destino = pasta_destino / novo_nome
        contador += 1

    return destino


def registrar_musica(destino):

    # Salva um caminho relativo no banco
    caminho_relativo = (
        Path("musicas") / destino.name
    ).as_posix()

    cadastrar_musica(
        destino.name,
        caminho_relativo
    )


def importar_musicas(arquivos):

    pasta_destino = obter_pasta_musicas()

    importadas = []

    for arquivo in arquivos:

        if Path(arquivo.name).suffix.lower() != ".mp3":
            continue

        destino = criar_destino(
            arquivo.name,
            pasta_destino
        )

        if arquivo.bytes is not None:

            destino.write_bytes(arquivo.bytes)

        elif arquivo.path:

            shutil.copy2(arquivo.path, destino)

        else:
            continue

        # Registrar no SQLite
        registrar_musica(destino)

        importadas.append(destino.name)

    return importadas


def importar_pasta(caminho):

    pasta_origem = Path(caminho)

    if not pasta_origem.is_dir():
        return []

    pasta_destino = obter_pasta_musicas()

    importadas = []

    for arquivo in pasta_origem.iterdir():

        if not arquivo.is_file():
            continue

        if arquivo.suffix.lower() != ".mp3":
            continue

        destino = criar_destino(
            arquivo.name,
            pasta_destino
        )

        shutil.copy2(arquivo, destino)

        # Registrar no SQLite
        registrar_musica(destino)

        importadas.append(destino.name)

    return importadas
