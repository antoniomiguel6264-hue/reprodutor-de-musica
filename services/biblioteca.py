import os
import shutil
from pathlib import Path

from database.conexao import conectar
from models.musica import cadastrar_musica
from models.playlist import (
    adicionar_musica,
    criar_playlist,
    listar_playlists,
)


def obter_pasta_musicas():
    """Retorna a pasta privada onde os MP3 são armazenados."""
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
    """Gera um nome de destino livre, sem sobrescrever outro MP3."""
    nome = Path(nome_arquivo).name
    destino = pasta_destino / nome
    contador = 1

    while destino.exists():
        novo_nome = f"{Path(nome).stem}_{contador}{Path(nome).suffix}"
        destino = pasta_destino / novo_nome
        contador += 1

    return destino


def registrar_musica(destino):
    """Registra o MP3 no SQLite e devolve o ID da música."""
    caminho_relativo = (Path("musicas") / destino.name).as_posix()

    cadastrar_musica(destino.name, caminho_relativo)

    conexao = conectar()
    try:
        registro = conexao.execute(
            "SELECT id FROM musicas WHERE caminho = ?",
            (caminho_relativo,),
        ).fetchone()

        if registro is None:
            raise RuntimeError(
                f"Não foi possível localizar o registro de {destino.name}."
            )

        return registro["id"]
    finally:
        conexao.close()


def obter_ou_criar_playlist(nome):
    """Reutiliza uma playlist com o mesmo nome ou cria uma nova."""
    nome = str(nome).strip()

    if not nome:
        raise ValueError("Não foi possível identificar o nome da pasta.")

    for playlist in listar_playlists():
        if playlist["nome"].strip().casefold() == nome.casefold():
            return playlist["id"]

    return criar_playlist(nome)


# Mantém compatibilidade com chamadas internas antigas.
_obter_ou_criar_playlist = obter_ou_criar_playlist


def _copiar_e_registrar(arquivo, pasta_destino):
    """Copia um MP3 para a pasta privada e registra no banco."""
    destino = criar_destino(arquivo.name, pasta_destino)

    shutil.copy2(arquivo, destino)

    try:
        musica_id = registrar_musica(destino)
    except Exception:
        destino.unlink(missing_ok=True)
        raise

    return destino, musica_id


def importar_arquivo_selecionado(arquivo):
    """Importa um arquivo recebido pelo FilePicker do Flet."""
    nome = getattr(arquivo, "name", None)

    if not nome or Path(nome).suffix.lower() != ".mp3":
        raise ValueError("O arquivo selecionado não é um MP3.")

    pasta_destino = obter_pasta_musicas()
    destino = criar_destino(nome, pasta_destino)

    dados = getattr(arquivo, "bytes", None)
    caminho = getattr(arquivo, "path", None)

    if dados is not None:
        destino.write_bytes(dados)
    elif caminho:
        shutil.copy2(caminho, destino)
    else:
        raise OSError(
            f"Não foi possível acessar o conteúdo do arquivo: {nome}"
        )

    try:
        registrar_musica(destino)
    except Exception:
        destino.unlink(missing_ok=True)
        raise

    return destino.name


def listar_arquivos_mp3(caminho):
    """Localiza MP3 na pasta selecionada e em todas as subpastas."""
    pasta_origem = Path(caminho)

    if not pasta_origem.is_dir():
        raise NotADirectoryError(
            "O caminho selecionado não é uma pasta acessível."
        )

    return sorted(
        (
            arquivo
            for arquivo in pasta_origem.rglob("*")
            if arquivo.is_file() and arquivo.suffix.lower() == ".mp3"
        ),
        key=lambda arquivo: str(arquivo).casefold(),
    )


def importar_arquivo_caminho(arquivo):
    """Importa um MP3 acessível por um caminho convencional."""
    arquivo = Path(arquivo)

    if not arquivo.is_file() or arquivo.suffix.lower() != ".mp3":
        raise ValueError("O arquivo não é um MP3 acessível.")

    destino, _ = _copiar_e_registrar(
        arquivo,
        obter_pasta_musicas(),
    )

    return destino.name


def importar_arquivo_caminho_para_playlist(arquivo, playlist_id):
    """
    Importa um MP3 para a biblioteca geral e o associa à playlist informada.

    É chamada individualmente pelo fluxo de progresso do main.py.
    """
    arquivo = Path(arquivo)

    if not arquivo.is_file() or arquivo.suffix.lower() != ".mp3":
        raise ValueError("O arquivo não é um MP3 acessível.")

    destino, musica_id = _copiar_e_registrar(
        arquivo,
        obter_pasta_musicas(),
    )

    adicionar_musica(playlist_id, musica_id)
    return destino.name


def importar_musicas(arquivos):
    """Importa vários arquivos selecionados individualmente."""
    importadas = []

    for arquivo in arquivos:
        try:
            importadas.append(importar_arquivo_selecionado(arquivo))
        except (OSError, ValueError):
            # Um arquivo inválido ou inacessível não interrompe o lote.
            continue

    return importadas


def importar_pasta(caminho):
    """
    Importa os MP3 de uma pasta e suas subpastas.

    A pasta selecionada vira uma única playlist com o mesmo nome.
    As músicas também entram na biblioteca geral.
    """
    pasta_origem = Path(caminho)

    if not pasta_origem.is_dir():
        raise NotADirectoryError(
            "O caminho selecionado não é uma pasta acessível."
        )

    arquivos = listar_arquivos_mp3(pasta_origem)

    if not arquivos:
        return []

    # A playlist só é criada quando há pelo menos um MP3 para importar.
    playlist_id = obter_ou_criar_playlist(pasta_origem.name)
    pasta_destino = obter_pasta_musicas()

    importadas = []

    for arquivo in arquivos:
        try:
            destino, musica_id = _copiar_e_registrar(
                arquivo,
                pasta_destino,
            )

            # A playlist já existente é reutilizada. A função do modelo
            # também verifica se a associação já existe.
            adicionar_musica(playlist_id, musica_id)

            importadas.append(destino.name)

        except (OSError, ValueError):
            # Continua a importação mesmo se um arquivo específico falhar.
            continue

    return importadas
