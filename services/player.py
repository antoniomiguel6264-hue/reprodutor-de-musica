from pathlib import Path

import flet as ft
import flet_audio as fta

from services.biblioteca import obter_pasta_musicas


def criar_reprodutor(
    ao_mudar_duracao=None,
    ao_mudar_posicao=None,
    ao_mudar_estado=None,
    ao_carregar=None,
):
    """Cria o serviço de áudio usado pela interface Android."""
    return fta.Audio(
        src=None,
        autoplay=False,
        volume=0.7,
        release_mode=fta.ReleaseMode.STOP,
        on_loaded=ao_carregar,
        on_duration_change=ao_mudar_duracao,
        on_position_change=ao_mudar_posicao,
        on_state_change=ao_mudar_estado,
    )


def obter_caminho_musica(caminho_relativo):
    """Localiza o MP3 na mesma pasta privada usada pela importação."""
    caminho_relativo = Path(caminho_relativo)

    if (
        caminho_relativo.is_absolute()
        or len(caminho_relativo.parts) != 2
        or caminho_relativo.parts[0] != "musicas"
    ):
        raise ValueError(
            f"Caminho de música inválido: {caminho_relativo}"
        )

    pasta_musicas = obter_pasta_musicas().resolve()
    arquivo = (pasta_musicas / caminho_relativo.name).resolve()

    if pasta_musicas not in arquivo.parents:
        raise ValueError("O caminho da música saiu da pasta privada.")

    if not arquivo.is_file():
        raise FileNotFoundError(
            f"Arquivo MP3 não encontrado: {arquivo}"
        )

    return arquivo


async def reproduzir(audio, caminho_relativo):
    arquivo = obter_caminho_musica(caminho_relativo)
    dados = arquivo.read_bytes()

    if not dados:
        raise ValueError(f"O arquivo está vazio: {arquivo.name}")

    print(
        f"[PLAYER] Arquivo encontrado: {arquivo} "
        f"({len(dados)} bytes)"
    )

    # Só tenta pausar quando já existe uma fonte carregada.
    fonte_anterior = (
        getattr(audio, "src", None) is not None
        or getattr(audio, "src_base64", None) is not None
    )
    if fonte_anterior:
        await audio.pause()

    # O Flet Audio aceita os bytes do arquivo diretamente em src.
    # src_base64 precisa ser limpo para não ter prioridade sobre src.
    if hasattr(audio, "src_base64"):
        audio.src_base64 = None

    audio.src = dados
    audio.update()

    print("[PLAYER] Fonte enviada ao Flet Audio. Iniciando reprodução...")
    await audio.play()
    print("[PLAYER] Comando play() concluído.")


async def pausar(audio):
    await audio.pause()


async def continuar(audio):
    await audio.resume()


async def buscar_trecho(audio, milissegundos):
    milissegundos = max(0, int(milissegundos))
    await audio.seek(ft.Duration(milliseconds=milissegundos))


def alterar_volume(audio, volume):
    volume = max(0.0, min(1.0, float(volume)))
    audio.volume = volume
    audio.update()
    return volume
