import asyncio
import json
import os
import random
import sys
import traceback
from pathlib import Path
from music_play_native import MusicPlayNative
import flet as ft

# Permite importar módulos que estão na raiz do projeto.
RAIZ_PROJETO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ_PROJETO))

from database.conexao import criar_tabela
from interface.android.biblioteca import criar_biblioteca, criar_resultados_busca
from interface.android.configuracoes import criar_configuracoes
from interface.android.home import criar_inicio
from interface.android.player import criar_player_compacto, criar_player_expandido
from interface.android.playlists import criar_playlists as montar_tela_playlists
from interface.android.estilo import (
    FUNDO, CARD, DESTAQUE, TEXTO, TEXTO_SECUNDARIO, BARRA_JANELA,
)
from models.musica import listar_musicas
from models.playlist import (
    adicionar_musica as salvar_musica_playlist,
    listar_musicas_playlist,
    listar_playlists,
)
from services.biblioteca import (
    importar_arquivo_selecionado,
    importar_arquivo_caminho,
    importar_arquivo_caminho_para_playlist,
    obter_ou_criar_playlist,
    listar_arquivos_mp3,
)
from services.player import (
    alterar_volume,
    buscar_trecho,
    continuar as continuar_audio,
    criar_reprodutor,
    pausar as pausar_audio,
    reproduzir,
)


DESKTOP_LARGURA = 1200
DESKTOP_ALTURA = 800

# Ative para testar a interface em formato de celular no Ubuntu.
MODO_TESTE_MOBILE = True
MOBILE_LARGURA = 390
MOBILE_ALTURA = 844


def main(page: ft.Page):

    # ======================================
    # CONFIGURAÇÕES
    # ======================================

    page.title = "Music Play"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = FUNDO
    page.padding = 0

    eh_linux = page.platform == ft.PagePlatform.LINUX
    eh_android = page.platform == ft.PagePlatform.ANDROID

    # No Android, a navegação/saída é controlada pelo próprio sistema.
    # Não registrar um manipulador personalizado para o botão/gesto Voltar.

    if eh_linux:
        if MODO_TESTE_MOBILE:
            # Simula o tamanho de uma tela de celular durante os testes no Ubuntu.
            page.window.width = MOBILE_LARGURA
            page.window.height = MOBILE_ALTURA
            page.window.resizable = False
        else:
            # Mantém o tamanho e o redimensionamento normais do desktop.
            page.window.width = DESKTOP_LARGURA
            page.window.height = DESKTOP_ALTURA
            page.window.min_width = 320
            page.window.min_height = 600
            page.window.resizable = True

        page.window.title_bar_hidden = True
        page.window.center()

    pasta_preferencias = Path(
        os.environ.get(
            "FLET_APP_STORAGE_DATA",
            str(Path.home() / ".config" / "music-play"),
        )
    )
    arquivo_preferencias = pasta_preferencias / "configuracoes.json"

    try:
        preferencias_salvas = json.loads(arquivo_preferencias.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        preferencias_salvas = {}

    estado = {
        "tela": "inicio",
        "player_expandido": False,
        "musicas": [],
        "fila_playlist": None,
        "fila_reproducao": [],
        "historico_reproducao": [],
        "playlist_id_atual": None,
        "musica_atual": None,
        "indice_atual": -1,
        "tocando": False,
        "audio_carregado": False,
        "posicao_ms": 0,
        "duracao_ms": 0,
        "volume": 0.7,
        "modo_repeticao": preferencias_salvas.get("modo_repeticao", "nenhum"),
        "modo_aleatorio": preferencias_salvas.get("modo_aleatorio", False),
        "busca_ativa": False,
        "termo_busca": "",
        "tema_visual": preferencias_salvas.get("tema_visual", "violeta"),
        "importacao": {
            "visivel": False, "total": 0, "processados": 0,
            "importadas": 0, "erros": 0, "arquivo_atual": "",
            "concluida": False,
        },
    }

    controles_player = {}
    controles_busca = {}

    def salvar_preferencias():
        try:
            pasta_preferencias.mkdir(parents=True, exist_ok=True)
            arquivo_preferencias.write_text(
                json.dumps(
                    {
                        "tema_visual": estado["tema_visual"],
                        "modo_aleatorio": estado["modo_aleatorio"],
                        "modo_repeticao": estado["modo_repeticao"],
                    },
                    ensure_ascii=False,
                    indent=4,
                ),
                encoding="utf-8",
            )
        except OSError as erro:
            print(f"Não foi possível salvar as configurações: {erro}")

    # ======================================
    # TEMPO DO PLAYER
    # ======================================

    def formatar_tempo(milissegundos):
        total_segundos = max(0, int(milissegundos / 1000))
        minutos, segundos = divmod(total_segundos, 60)
        return f"{minutos}:{segundos:02d}"

    def atualizar_controles_player():
        musica = estado["musica_atual"]
        nome = musica["nome"] if musica else "Nenhuma música"
        subtitulo = "Tocando agora" if estado["tocando"] else (
            "Pausado" if musica else "Selecione uma música"
        )
        icone_play = ft.Icons.PAUSE if estado["tocando"] else ft.Icons.PLAY_ARROW

        titulo_compacto = controles_player.get("titulo_compacto")
        subtitulo_compacto = controles_player.get("subtitulo_compacto")
        botao_compacto = controles_player.get("botao_compacto")
        progresso_compacto = controles_player.get("progresso_compacto")

        if titulo_compacto:
            titulo_compacto.value = nome
        if subtitulo_compacto:
            subtitulo_compacto.value = subtitulo
        if botao_compacto:
            botao_compacto.icon = icone_play
            botao_compacto.disabled = musica is None
        if progresso_compacto:
            progresso_compacto.value = (
                min(estado["posicao_ms"] / estado["duracao_ms"], 1)
                if estado["duracao_ms"] > 0 else 0
            )

        titulo_expandido = controles_player.get("titulo_expandido")
        subtitulo_expandido = controles_player.get("subtitulo_expandido")
        slider_posicao = controles_player.get("slider_posicao")
        texto_posicao = controles_player.get("texto_posicao")
        texto_duracao = controles_player.get("texto_duracao")
        botao_expandido = controles_player.get("botao_expandido")
        slider_volume = controles_player.get("slider_volume")
        texto_volume = controles_player.get("texto_volume")
        botao_repetir = controles_player.get("botao_repetir")
        botao_aleatorio = controles_player.get("botao_aleatorio")

        if titulo_expandido:
            titulo_expandido.value = (
                musica["nome"] if musica else "Nenhuma música selecionada"
            )
        if subtitulo_expandido:
            subtitulo_expandido.value = subtitulo
        if slider_posicao:
            slider_posicao.max = max(estado["duracao_ms"], 1)
            slider_posicao.value = min(
                estado["posicao_ms"],
                max(estado["duracao_ms"], 1),
            )
            slider_posicao.disabled = musica is None or estado["duracao_ms"] <= 0
        if texto_posicao:
            texto_posicao.value = formatar_tempo(estado["posicao_ms"])
        if texto_duracao:
            texto_duracao.value = formatar_tempo(estado["duracao_ms"])
        if botao_expandido:
            botao_expandido.icon = (
                ft.Icons.PAUSE_CIRCLE_FILLED
                if estado["tocando"]
                else ft.Icons.PLAY_CIRCLE_FILLED
            )
            botao_expandido.disabled = musica is None
        if slider_volume:
            slider_volume.value = estado["volume"]
        if texto_volume:
            texto_volume.value = f"{round(estado['volume'] * 100)}%"
        if botao_aleatorio:
            aleatorio_ativo = estado["modo_aleatorio"]
            botao_aleatorio.icon_color = DESTAQUE if aleatorio_ativo else TEXTO_SECUNDARIO
            botao_aleatorio.tooltip = (
                "Reprodução aleatória: ativada"
                if aleatorio_ativo
                else "Reprodução aleatória: desativada"
            )
            botao_aleatorio.disabled = musica is None

        if botao_repetir:
            repetir_ativo = estado["modo_repeticao"] == "musica"
            botao_repetir.icon = (
                ft.Icons.REPEAT_ONE if repetir_ativo else ft.Icons.REPEAT
            )
            botao_repetir.icon_color = DESTAQUE if repetir_ativo else TEXTO_SECUNDARIO
            botao_repetir.tooltip = (
                "Repetir música: ativado"
                if repetir_ativo
                else "Repetir música: desativado"
            )
            botao_repetir.disabled = musica is None

        if page.controls:
            page.update()

    # ======================================
    # EVENTOS DO ÁUDIO
    # ======================================

    def ao_carregar_audio(e):
        print("[PLAYER] O Flet Audio informou que a faixa foi carregada.")

    def ao_mudar_duracao(e):
        duracao = getattr(e, "duration", None)
        if duracao is not None:
            estado["duracao_ms"] = int(
                getattr(duracao, "in_milliseconds", 0)
            )
            atualizar_controles_player()

    def ao_mudar_posicao(e):
        estado["posicao_ms"] = int(getattr(e, "position", 0))
        atualizar_controles_player()

    async def ao_mudar_estado(e):
        situacao = str(getattr(e, "state", "")).lower()

        if "completed" in situacao:
            musica = estado["musica_atual"]

            if musica and estado["modo_repeticao"] == "musica":
                try:
                    estado["posicao_ms"] = 0
                    estado["tocando"] = False
                    atualizar_controles_player()
                    await reproduzir(audio, musica["caminho"])
                    estado["audio_carregado"] = True
                    estado["tocando"] = True
                except Exception as erro:
                    estado["tocando"] = False
                    print(f"[PLAYER] Erro ao repetir música: {erro}")
                    traceback.print_exc()

            else:
                await tocar_proxima(automatico=True)

        elif "playing" in situacao:
            estado["tocando"] = True
        elif any(palavra in situacao for palavra in ("paused", "stopped")):
            estado["tocando"] = False

        atualizar_controles_player()

    audio = criar_reprodutor(
        ao_mudar_duracao=ao_mudar_duracao,
        ao_mudar_posicao=ao_mudar_posicao,
        ao_mudar_estado=ao_mudar_estado,
        ao_carregar=ao_carregar_audio,
    )
    page.services.append(audio)
    audio_nativo = MusicPlayNative()
    # ======================================
    # SELETORES DE ARQUIVOS
    # ======================================

    seletor_musicas = ft.FilePicker()
    page.services.append(seletor_musicas)

    # ======================================
    # ADICIONAR MÚSICA À PLAYLIST PELO PLAYER
    # ======================================

    lista_playlists_player = ft.Column(spacing=8, tight=True, scroll=ft.ScrollMode.AUTO)
    mensagem_playlist_player = ft.Text("", color=TEXTO_SECUNDARIO, size=12)

    def fechar_dialogo_playlist_player(e=None):
        dialogo_playlist_player.open = False
        page.update()

    def adicionar_musica_playlist_player(playlist):
        musica = estado["musica_atual"]
        if not musica:
            return

        try:
            salvar_musica_playlist(playlist["id"], musica["id"])
            mensagem_playlist_player.value = (
                f"'{musica['nome']}' foi adicionada à playlist '{playlist['nome']}'."
            )
            mensagem_playlist_player.color = DESTAQUE
            lista_playlists_player.controls = [mensagem_playlist_player]
            dialogo_playlist_player.actions = [
                ft.TextButton("Fechar", on_click=fechar_dialogo_playlist_player)
            ]
            page.update()
        except ValueError:
            mensagem_playlist_player.value = "Essa música já está nessa playlist."
            mensagem_playlist_player.color = TEXTO_SECUNDARIO
            page.update()
        except Exception as erro:
            mensagem_playlist_player.value = f"Não foi possível adicionar: {erro}"
            mensagem_playlist_player.color = "#FF7777"
            page.update()

    dialogo_playlist_player = ft.AlertDialog(
        modal=True,
        title=ft.Text("Adicionar à playlist"),
        content=ft.Container(
            width=340,
            content=ft.Column(
                controls=[lista_playlists_player, mensagem_playlist_player],
                tight=True,
                scroll=ft.ScrollMode.AUTO,
            ),
        ),
        actions=[
            ft.TextButton("Cancelar", on_click=fechar_dialogo_playlist_player)
        ],
    )
    page.overlay.append(dialogo_playlist_player)

    def abrir_dialogo_playlist_player(e=None):
        musica = estado["musica_atual"]
        if not musica:
            return

        playlists = listar_playlists()
        mensagem_playlist_player.value = ""
        lista_playlists_player.controls.clear()

        if not playlists:
            lista_playlists_player.controls.append(
                ft.Text(
                    "Você ainda não criou nenhuma playlist. Crie uma na aba Playlists e volte aqui.",
                    color=TEXTO_SECUNDARIO,
                )
            )
        else:
            for playlist in playlists:
                lista_playlists_player.controls.append(
                    ft.Container(
                        bgcolor=CARD,
                        border_radius=10,
                        padding=ft.Padding(10, 8, 10, 8),
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.QUEUE_MUSIC, color=DESTAQUE),
                                ft.Text(playlist["nome"], expand=True, max_lines=1),
                                ft.Icon(ft.Icons.ADD_CIRCLE_OUTLINE, color=DESTAQUE),
                            ],
                        ),
                        on_click=lambda ev, p=playlist: adicionar_musica_playlist_player(p),
                    )
                )

        dialogo_playlist_player.actions = [
            ft.TextButton("Cancelar", on_click=fechar_dialogo_playlist_player)
        ]
        dialogo_playlist_player.open = True
        page.update()

    # ======================================
    # DIMENSÕES
    # ======================================

    def dimensoes():
        return page.width or 360, page.height or 800

    # ======================================
    # REPRODUÇÃO DE MÚSICAS
    # ======================================

    async def tocar_musica(musica, fila_playlist=None, preservar_fila=False):
        """Toca uma faixa e, quando necessário, monta as próximas músicas."""
        try:
            print(f"[PLAYER] Solicitação para tocar: {musica.get('nome', 'sem nome')}")
            print(f"[PLAYER] Caminho registrado no banco: {musica.get('caminho')}")

            musicas = listar_musicas()
            estado["musicas"] = musicas
            fila_origem = fila_playlist if fila_playlist is not None else musicas

            indice = next(
                (i for i, item in enumerate(fila_origem)
                 if item.get("id") == musica.get("id")),
                -1,
            )

            if not preservar_fila:
                estado["fila_playlist"] = fila_playlist
                if fila_playlist is None:
                    estado["playlist_id_atual"] = None
                estado["fila_reproducao"] = (
                    list(fila_origem[indice + 1:]) if indice >= 0 else []
                )
                estado["historico_reproducao"] = []

            estado["musica_atual"] = musica
            estado["indice_atual"] = indice
            estado["posicao_ms"] = 0
            estado["duracao_ms"] = 0
            estado["tocando"] = False
            estado["audio_carregado"] = False
            atualizar_controles_player()

            await reproduzir(audio, musica["caminho"])

            estado["audio_carregado"] = True
            estado["tocando"] = True
            atualizar_controles_player()
            if estado["player_expandido"]:
                atualizar()

        except Exception as erro:
            estado["tocando"] = False
            estado["audio_carregado"] = False
            print(f"[PLAYER] ERRO AO REPRODUZIR: {erro}")
            traceback.print_exc()
            atualizar_controles_player()

    async def alternar_reproducao(e=None):
        musica = estado["musica_atual"]
        if not musica:
            if estado["fila_reproducao"]:
                await tocar_proxima()
            return

        try:
            if estado["tocando"]:
                await pausar_audio(audio)
                estado["tocando"] = False
            elif estado["audio_carregado"]:
                if (
                    estado["duracao_ms"] > 0
                    and estado["posicao_ms"] >= estado["duracao_ms"] - 500
                ):
                    estado["posicao_ms"] = 0
                    await reproduzir(audio, musica["caminho"])
                else:
                    await continuar_audio(audio)
                estado["tocando"] = True
            else:
                await reproduzir(audio, musica["caminho"])
                estado["audio_carregado"] = True
                estado["tocando"] = True

        except Exception as erro:
            print(f"[PLAYER] ERRO AO CONTROLAR REPRODUÇÃO: {erro}")
            traceback.print_exc()
            estado["tocando"] = False

        atualizar_controles_player()

    def alternar_aleatorio(e=None):
        estado["modo_aleatorio"] = not estado["modo_aleatorio"]
        salvar_preferencias()
        atualizar_controles_player()

    async def tocar_indice(indice):
        fila = estado["fila_playlist"]
        if fila is None:
            fila = listar_musicas()
            estado["musicas"] = fila

        if not fila:
            return

        indice = indice % len(fila)
        await tocar_musica(
            fila[indice],
            fila_playlist=fila if estado["fila_playlist"] is not None else None,
        )

    async def tocar_musica_da_fila(musica):
        """Toca uma faixa escolhida nas próximas músicas."""
        fila = estado["fila_reproducao"]
        indice = next(
            (i for i, item in enumerate(fila) if item.get("id") == musica.get("id")),
            None,
        )
        if indice is None:
            return

        atual = estado["musica_atual"]
        if atual:
            estado["historico_reproducao"].append(atual)

        estado["fila_reproducao"] = fila[indice + 1:]
        await tocar_musica(
            musica,
            fila_playlist=estado["fila_playlist"],
            preservar_fila=True,
        )
        if estado["player_expandido"]:
            atualizar()

    async def tocar_proxima(e=None, automatico=False):
        fila = estado["fila_reproducao"]
        if not fila:
            if automatico:
                estado["tocando"] = False
                estado["audio_carregado"] = False
                estado["posicao_ms"] = estado["duracao_ms"]
                atualizar_controles_player()
            return

        if estado["modo_aleatorio"] and len(fila) > 1:
            indice = random.randrange(len(fila))
        else:
            indice = 0

        musica = fila.pop(indice)
        atual = estado["musica_atual"]
        if atual:
            estado["historico_reproducao"].append(atual)

        await tocar_musica(
            musica,
            fila_playlist=estado["fila_playlist"],
            preservar_fila=True,
        )
        if estado["player_expandido"]:
            atualizar()

    async def tocar_anterior(e=None):
        historico = estado["historico_reproducao"]
        if not historico:
            return

        atual = estado["musica_atual"]
        anterior = historico.pop()
        if atual:
            estado["fila_reproducao"].insert(0, atual)

        await tocar_musica(
            anterior,
            fila_playlist=estado["fila_playlist"],
            preservar_fila=True,
        )
        if estado["player_expandido"]:
            atualizar()

    def remover_musica_fila(musica):
        fila = estado["fila_reproducao"]
        estado["fila_reproducao"] = [
            item for item in fila if item.get("id") != musica.get("id")
        ]
        atualizar()

    def limpar_fila(e=None):
        estado["fila_reproducao"] = []
        atualizar()

    async def tocar_musica_playlist(playlist_id, musica_id):
        fila = listar_musicas_playlist(playlist_id)
        musica = next((item for item in fila if item["id"] == musica_id), None)
        if musica is None:
            print("[PLAYLIST] Música não encontrada na playlist.")
            return
        await tocar_musica(musica, fila_playlist=fila)
        estado["playlist_id_atual"] = playlist_id

    def atualizar_fila_playlist_reordenada(playlist_id, nova_fila):
        """Mantém a fila do player sincronizada com a ordem salva no SQLite."""
        if estado["playlist_id_atual"] != playlist_id or estado["fila_playlist"] is None:
            return

        musica_atual = estado["musica_atual"]
        estado["fila_playlist"] = nova_fila
        if musica_atual:
            estado["indice_atual"] = next(
                (i for i, item in enumerate(nova_fila) if item.get("id") == musica_atual.get("id")),
                -1,
            )

    def previsualizar_posicao(e):
        texto = controles_player.get("texto_posicao")
        if texto:
            texto.value = formatar_tempo(int(float(e.control.value)))
            texto.update()

    async def alterar_posicao(e):
        if not estado["musica_atual"]:
            return

        valor = int(float(e.control.value))
        estado["posicao_ms"] = valor
        try:
            await buscar_trecho(audio, valor)
        except Exception as erro:
            print(f"Erro ao avançar na música: {erro}")

        atualizar_controles_player()

    def alternar_repeticao(e=None):
        estado["modo_repeticao"] = (
            "nenhum"
            if estado["modo_repeticao"] == "musica"
            else "musica"
        )
        salvar_preferencias()
        atualizar_controles_player()

    def aplicar_cor_tema(tema):
        cor = "#60A5FA" if tema == "azul" else "#A78BFA"

        # Atualiza a cor de destaque nas telas Android.
        import interface.android.biblioteca as biblioteca_ui
        import interface.android.configuracoes as configuracoes_ui
        import interface.android.estilo as estilo_ui
        import interface.android.home as home_ui
        import interface.android.player as player_ui
        import interface.android.playlists as playlists_ui

        for modulo in (biblioteca_ui, configuracoes_ui, estilo_ui, home_ui, player_ui, playlists_ui):
            if hasattr(modulo, "DESTAQUE"):
                modulo.DESTAQUE = cor

        globals()["DESTAQUE"] = cor

    def configurar_aleatorio(e):
        estado["modo_aleatorio"] = bool(e.control.value)
        salvar_preferencias()
        atualizar_controles_player()

    def configurar_repeticao(e):
        estado["modo_repeticao"] = "musica" if e.control.value else "nenhum"
        salvar_preferencias()
        atualizar_controles_player()

    def alterar_tema_visual(e):
        estado["tema_visual"] = e.control.value or "violeta"
        salvar_preferencias()
        aplicar_cor_tema(estado["tema_visual"])
        atualizar()

    def abrir_gerenciamento_armazenamento(e=None):
        navegar("biblioteca")

    def alterar_volume_player(e):
        try:
            estado["volume"] = alterar_volume(
                audio,
                float(e.control.value),
            )
        except Exception as erro:
            print(f"Erro ao alterar volume: {erro}")

    # ======================================
    # IMPORTAÇÃO DE MÚSICAS
    # ======================================

    def atualizar_progresso_importacao(arquivo_atual=None, concluida=False):
        progresso = estado["importacao"]
        if arquivo_atual is not None:
            progresso["arquivo_atual"] = Path(str(arquivo_atual)).name
        progresso["concluida"] = concluida
        atualizar()

    async def executar_importacao(itens, importar_item, origem):
        progresso = estado["importacao"]
        progresso.update({
            "visivel": True,
            "total": len(itens),
            "processados": 0,
            "importadas": 0,
            "erros": 0,
            "arquivo_atual": "Preparando importação...",
            "concluida": False,
        })
        atualizar()

        if not itens:
            progresso.update({
                "arquivo_atual": "Nenhum arquivo MP3 encontrado.",
                "concluida": True,
            })
            atualizar()
            return

        for item in itens:
            nome = getattr(item, "name", None) or Path(str(item)).name
            progresso["arquivo_atual"] = nome
            atualizar()

            try:
                await asyncio.to_thread(importar_item, item)
                progresso["importadas"] += 1
            except Exception as erro:
                progresso["erros"] += 1
                print(f"Erro ao importar {nome}: {erro}")

            progresso["processados"] += 1
            atualizar()
            # Deixa a interface redesenhar a barra entre os arquivos.
            await asyncio.sleep(0)

        estado["musicas"] = listar_musicas()
        progresso["concluida"] = True
        progresso["arquivo_atual"] = (
            f"Importação de {origem} concluída."
        )
        atualizar()
        print(
            f"Importação concluída: {progresso['importadas']} importada(s), "
            f"{progresso['erros']} erro(s)."
        )

    async def selecionar_musicas(e):
        try:
            arquivos = await seletor_musicas.pick_files(
                dialog_title="Selecionar músicas",
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["mp3"],
                allow_multiple=True,
                with_data=True,
            )
            if not arquivos:
                return

            arquivos_mp3 = [
                arquivo for arquivo in arquivos
                if Path(arquivo.name).suffix.lower() == ".mp3"
            ]
            await executar_importacao(
                arquivos_mp3,
                importar_arquivo_selecionado,
                "dos arquivos selecionados",
            )
        except Exception as erro:
            print(f"Erro ao importar músicas: {erro}")

    async def selecionar_pasta(e):
        try:
            caminho = await seletor_musicas.get_directory_path(
                dialog_title="Selecionar pasta de músicas"
            )
            if not caminho:
                return

            arquivos = await asyncio.to_thread(listar_arquivos_mp3, caminho)

            if not arquivos:
                await executar_importacao(
                    [],
                    importar_arquivo_caminho,
                    "da pasta selecionada",
                )
                return

            # A pasta selecionada representa uma única playlist.
            # Subpastas não geram playlists separadas.
            playlist_id = await asyncio.to_thread(
                obter_ou_criar_playlist,
                Path(caminho).name,
            )

            await executar_importacao(
                arquivos,
                lambda arquivo: importar_arquivo_caminho_para_playlist(
                    arquivo,
                    playlist_id,
                ),
                "da pasta selecionada",
            )
        except Exception as erro:
            progresso = estado["importacao"]
            progresso.update({
                "visivel": True,
                "total": 0,
                "processados": 0,
                "importadas": 0,
                "erros": 1,
                "arquivo_atual": f"Não foi possível acessar a pasta: {erro}",
                "concluida": True,
            })
            atualizar()
            print(f"Erro ao importar pasta: {erro}")

    # ======================================
    # FECHAR JANELA (SOMENTE DESKTOP)
    # ======================================

    # Esta função é usada exclusivamente pelo X da barra personalizada do Linux.
    # No Android, o fechamento permanece sob controle do sistema operacional.
    async def fechar_janela(e):
        await page.window.close()

    # ======================================
    # BARRA DE TÍTULO PERSONALIZADA
    # ======================================

    def criar_barra_janela():
        return ft.Container(
            height=38,
            bgcolor=BARRA_JANELA,
            content=ft.Row(
                controls=[
                    ft.WindowDragArea(
                        expand=True,
                        content=ft.Container(
                            padding=ft.Padding(14, 0, 0, 0),
                            alignment=ft.Alignment.CENTER_LEFT,
                            content=ft.Row(
                                controls=[
                                    ft.Icon(
                                        ft.Icons.MUSIC_NOTE,
                                        color=DESTAQUE,
                                        size=17,
                                    ),
                                    ft.Text(
                                        "Music Play",
                                        size=12,
                                        weight=ft.FontWeight.BOLD,
                                        color=TEXTO,
                                    ),
                                ],
                                spacing=7,
                            ),
                        ),
                    ),
                    ft.IconButton(
                        icon=ft.Icons.CLOSE,
                        icon_color=TEXTO_SECUNDARIO,
                        icon_size=17,
                        tooltip="Fechar aplicativo",
                        on_click=fechar_janela,
                    ),
                ],
                spacing=0,
            ),
        )

    # ======================================
    # PESQUISA GLOBAL
    # ======================================

    def abrir_busca(e=None):
        estado["busca_ativa"] = True
        estado["termo_busca"] = ""
        atualizar()
        campo = controles_busca.get("campo")
        if campo:
            campo.focus()
            campo.update()

    def fechar_busca(e=None):
        estado["busca_ativa"] = False
        estado["termo_busca"] = ""
        controles_busca.clear()
        atualizar()

    def ao_pesquisar(e):
        estado["termo_busca"] = e.control.value or ""
        resultados = controles_busca.get("resultados")
        if resultados:
            resultados.content = criar_resultados_busca(
                musicas=estado["musicas"],
                termo=estado["termo_busca"],
                on_tocar=tocar_musica,
            )
            resultados.update()

    # ======================================
    # CABEÇALHO
    # ======================================

    def criar_cabecalho():
        largura, _ = dimensoes()

        if estado["busca_ativa"]:
            campo = ft.TextField(
                hint_text="Pesquisar músicas...",
                value=estado["termo_busca"],
                on_change=ao_pesquisar,
                autofocus=True,
                expand=True,
                dense=True,
                text_size=14,
                border_color=DESTAQUE,
                focused_border_color=DESTAQUE,
                bgcolor=CARD,
                border_radius=12,
                content_padding=ft.Padding(12, 8, 12, 8),
            )
            controles_busca["campo"] = campo
            controles = [
                campo,
                ft.IconButton(
                    icon=ft.Icons.CLOSE,
                    icon_color=TEXTO_SECUNDARIO,
                    tooltip="Fechar pesquisa",
                    on_click=fechar_busca,
                ),
            ]
        else:
            # No Android, o cabeçalho fica limpo: sem título e sem ícone.
            # No desktop, a identidade visual original é mantida.
            controles = []

            if not eh_android:
                controles.extend([
                    ft.Icon(
                        ft.Icons.MUSIC_NOTE,
                        color=DESTAQUE,
                        size=30,
                    ),
                    ft.Text(
                        "Music Play",
                        size=21 if largura < 400 else 23,
                        weight=ft.FontWeight.BOLD,
                        color=TEXTO,
                        expand=True,
                    ),
                ])

            controles.append(
                ft.IconButton(
                    icon=ft.Icons.SEARCH,
                    icon_color=TEXTO_SECUNDARIO,
                    tooltip="Pesquisar músicas",
                    on_click=abrir_busca,
                )
            )

        return ft.Container(
            padding=ft.Padding(18, 12, 18, 8),
            content=ft.Row(controls=controles),
        )

    # ======================================
    # PLAYLISTS
    # ======================================

    def criar_playlists():
        return ft.Column(
            controls=[
                ft.Text(
                    "Playlists",
                    size=23,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    "Organize suas músicas favoritas.",
                    color=TEXTO_SECUNDARIO,
                    size=13,
                ),
                ft.Container(
                    bgcolor=CARD,
                    border_radius=16,
                    padding=22,
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.QUEUE_MUSIC,
                                color=DESTAQUE,
                                size=42,
                            ),
                            ft.Text(
                                "Nenhuma playlist encontrada",
                                weight=ft.FontWeight.BOLD,
                                size=15,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                    ),
                ),
            ],
            spacing=18,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

    # ======================================
    # NAVEGAÇÃO INFERIOR
    # ======================================

    def criar_navegacao():
        def item_nav(nome, icone):
            selecionado = estado["tela"] == nome
            cor = DESTAQUE if selecionado else TEXTO_SECUNDARIO
            rotulos = {
                "inicio": "Início",
                "biblioteca": "Biblioteca",
                "playlists": "Playlists",
                "configuracoes": "Configurações",
            }

            largura, _ = dimensoes()
            mostrar_rotulo = largura >= 350

            return ft.Container(
                expand=True,
                bgcolor="#302A3D" if selecionado else None,
                border_radius=12,
                padding=ft.Padding(3, 7, 3, 6),
                on_click=lambda e: navegar(nome),
                tooltip=rotulos.get(nome, nome.capitalize()),
                content=ft.Column(
                    controls=[
                        ft.Icon(icone, color=cor, size=22 if largura < 350 else 23),
                        *([
                            ft.Text(
                                rotulos.get(nome, nome.capitalize()),
                                color=cor,
                                size=9 if largura < 390 else 10,
                                weight=(
                                    ft.FontWeight.BOLD
                                    if selecionado
                                    else ft.FontWeight.NORMAL
                                ),
                                max_lines=1,
                            )
                        ] if mostrar_rotulo else []),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=3,
                    tight=True,
                ),
            )

        navegacao = ft.Container(
            bgcolor=FUNDO,
            border=ft.Border.all(1, "#302A3D"),
            padding=ft.Padding(8, 5, 8, 8),
            content=ft.Row(
                controls=[
                    item_nav("inicio", ft.Icons.HOME),
                    item_nav("biblioteca", ft.Icons.LIBRARY_MUSIC),
                    item_nav("playlists", ft.Icons.QUEUE_MUSIC),
                    item_nav("configuracoes", ft.Icons.SETTINGS),
                ],
                spacing=0,
            ),
        )

        # Reserva o espaço das barras do sistema no Android, evitando
        # que a navegação do aplicativo fique sob os botões/gestos do sistema.
        if eh_android:
            return ft.SafeArea(
                content=navegacao,
                avoid_intrusions_bottom=True,
                avoid_intrusions_top=False,
            )

        return navegacao

    # ======================================
    # NAVEGAÇÃO E PLAYER
    # ======================================

    def navegar(tela):
        estado["tela"] = tela
        atualizar()

    def abrir_player():
        estado["player_expandido"] = True
        atualizar()

    def fechar_player():
        estado["player_expandido"] = False
        atualizar()

    # ======================================
    # ATUALIZAÇÃO DA INTERFACE
    # ======================================

    def criar_painel_importacao():
        progresso = estado["importacao"]
        if not progresso["visivel"]:
            return None

        total = progresso["total"]
        processados = progresso["processados"]
        valor = processados / total if total else (1 if progresso["concluida"] else 0)
        titulo = (
            "Importação concluída"
            if progresso["concluida"]
            else "Importando músicas..."
        )
        return ft.Container(
            bgcolor=CARD,
            border_radius=12,
            padding=12,
            margin=ft.Margin(12, 8, 12, 0),
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(titulo, weight=ft.FontWeight.BOLD, size=13),
                            ft.Text(f"{processados}/{total}", color=DESTAQUE, size=12),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.ProgressBar(value=valor, color=DESTAQUE, bgcolor="#494253"),
                    ft.Text(
                        progresso["arquivo_atual"],
                        size=11,
                        color=TEXTO_SECUNDARIO,
                        max_lines=2,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    ft.Text(
                        f"{progresso['importadas']} importada(s)  •  "
                        f"{progresso['erros']} erro(s)",
                        size=11,
                        color=TEXTO_SECUNDARIO,
                    ),
                ],
                spacing=6,
                tight=True,
            ),
        )

    def atualizar(e=None):
        page.controls.clear()
        controles = []
        player_animado = None

        if eh_linux:
            controles.append(criar_barra_janela())

        if estado["player_expandido"]:
            controles_player.clear()
            player_animado = ft.Container(
                bgcolor=FUNDO,
                padding=ft.Padding(12, 8, 12, 12),
                expand=True,
                opacity=0,
                scale=0.97,
                animate_opacity=ft.Animation(280, ft.AnimationCurve.EASE_OUT),
                animate_scale=ft.Animation(280, ft.AnimationCurve.EASE_OUT),
                content=criar_player_expandido(
                    estado=estado,
                    controles_player=controles_player,
                    formatar_tempo=formatar_tempo,
                    alternar_reproducao=alternar_reproducao,
                    tocar_anterior=tocar_anterior,
                    tocar_proxima=tocar_proxima,
                    previsualizar_posicao=previsualizar_posicao,
                    alterar_posicao=alterar_posicao,
                    alterar_volume_player=alterar_volume_player,
                    alternar_repeticao=alternar_repeticao,
                    alternar_aleatorio=alternar_aleatorio,
                    adicionar_a_playlist=abrir_dialogo_playlist_player,
                    tocar_musica_fila=tocar_musica_da_fila,
                    remover_musica_fila=remover_musica_fila,
                    limpar_fila=limpar_fila,
                    fechar_player=fechar_player,
                    dimensoes=dimensoes,
                ),
            )
            controles.append(player_animado)
        else:
            controles_player.clear()

            if estado["busca_ativa"]:
                resultados = ft.Container(
                    content=criar_resultados_busca(
                        musicas=estado["musicas"],
                        termo=estado["termo_busca"],
                        on_tocar=tocar_musica,
                    ),
                    expand=True,
                )
                controles_busca["resultados"] = resultados
                conteudo = ft.Column(
                    controls=[
                        ft.Text("Resultados da pesquisa", size=21, weight=ft.FontWeight.BOLD),
                        resultados,
                    ],
                    spacing=12,
                    expand=True,
                )
            elif estado["tela"] == "inicio":
                conteudo = criar_inicio(
                    musicas=estado["musicas"],
                    on_tocar=tocar_musica,
                    on_biblioteca=lambda: navegar("biblioteca"),
                    on_playlists=lambda: navegar("playlists"),
                    on_importar=selecionar_musicas,
                    largura=dimensoes()[0],
                )
            elif estado["tela"] == "biblioteca":
                conteudo = criar_biblioteca(
                    on_importar=selecionar_musicas,
                    on_importar_pasta=selecionar_pasta,
                    on_tocar=tocar_musica,
                )
            elif estado["tela"] == "configuracoes":
                conteudo = criar_configuracoes(
                    musicas=listar_musicas(),
                    tema_visual=estado["tema_visual"],
                    modo_aleatorio=estado["modo_aleatorio"],
                    modo_repeticao=estado["modo_repeticao"],
                    on_tema=alterar_tema_visual,
                    on_aleatorio=configurar_aleatorio,
                    on_repeticao=configurar_repeticao,
                    on_gerenciar_armazenamento=abrir_gerenciamento_armazenamento,
                )
            else:
                conteudo = montar_tela_playlists(page, tocar_musica_playlist, atualizar_fila_playlist_reordenada)

            controles.append(
                ft.Column(
                    controls=[
                        criar_cabecalho(),
                        *([criar_painel_importacao()] if criar_painel_importacao() else []),
                        ft.Container(
                            content=conteudo,
                            padding=ft.Padding(
                                max(12, min(24, int((dimensoes()[0] or 360) * 0.045))),
                                10,
                                max(12, min(24, int((dimensoes()[0] or 360) * 0.045))),
                                10,
                            ),
                            expand=True,
                        ),
                        criar_player_compacto(
                            estado=estado,
                            controles_player=controles_player,
                            alternar_reproducao=alternar_reproducao,
                            tocar_proxima=tocar_proxima,
                            abrir_player=abrir_player,
                        ),
                        criar_navegacao(),
                    ],
                    spacing=0,
                    expand=True,
                )
            )

        page.add(
            ft.Column(
                controls=controles,
                spacing=0,
                expand=True,
            )
        )
        page.update()

        if player_animado:
            player_animado.opacity = 1
            player_animado.scale = 1
            player_animado.update()

    # ======================================
    # INICIALIZAÇÃO
    # ======================================

    page.on_resized = atualizar

    criar_tabela()
    aplicar_cor_tema(estado["tema_visual"])
    estado["musicas"] = listar_musicas()
    atualizar()


ft.run(main)
