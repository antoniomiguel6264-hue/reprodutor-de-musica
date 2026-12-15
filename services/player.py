
import os
from pathlib import Path

import flet_audio as fta


def criar_reprodutor(
    ao_mudar_duracao=None,
    ao_mudar_posicao=None
):

    return fta.Audio(
        src=None,
        autoplay=False,
        volume=0.7,
        release_mode=fta.ReleaseMode.STOP,

        # Eventos de reprodução
        on_duration_change=ao_mudar_duracao,
        on_position_change=ao_mudar_posicao
    )


def obter_caminho_musica(caminho_relativo):

    pasta_dados = os.environ.get("FLET_APP_STORAGE_DATA")

    if pasta_dados:
        pasta_base = Path(pasta_dados)
    else:
        pasta_base = (
            Path.home()
            / ".local"
            / "share"
            / "reprodutor-musical"
        )

    pasta_base = pasta_base.resolve()

    arquivo = (pasta_base / caminho_relativo).resolve()

    if pasta_base not in arquivo.parents:
        raise ValueError("Caminho de música inválido.")

    if not arquivo.is_file():
        raise FileNotFoundError(
            f"Música não encontrada: {arquivo.name}"
        )

    return arquivo


async def reproduzir(audio, caminho_relativo):

    arquivo = obter_caminho_musica(caminho_relativo)

    # Interromper a reprodução anterior
    await audio.pause()

    # Carregar a nova música
    audio.src = arquivo.read_bytes()

    audio.update()

    # Iniciar reprodução
    await audio.play()


async def pausar(audio):

    await audio.pause()


async def continuar(audio):

    await audio.resume()


async def buscar_trecho(audio, milissegundos):

    await audio.seek(
        __import__("flet").Duration(
            milliseconds=int(milissegundos)
        )
    )


def alterar_volume(audio, volume):

    volume = max(0.0, min(1.0, volume))

    audio.volume = volume
    audio.update()

    return volume
