
import random

import flet as ft
import flet_audio as fta

# Telas
# Telas - Desktop
from interface.desktop.home import criar_home
from interface.desktop.biblioteca import criar_biblioteca
from interface.desktop.playlists import criar_playlists

# Serviços da biblioteca
from services.biblioteca import (
    importar_musicas,
    importar_pasta
)

# Serviço de áudio
from services.player import (
    criar_reprodutor,
    reproduzir,
    pausar,
    continuar,
    buscar_trecho,
    alterar_volume
)

# Banco de dados
from database.conexao import criar_tabela
from models.musica import listar_musicas
from models.playlist import (
    listar_playlists,
    listar_musicas_playlist,
    adicionar_musica
)


def main(page: ft.Page):

    criar_tabela()

    # =====================================
    # CONFIGURAÇÕES DA JANELA
    # =====================================

    page.title = "Reprodutor Musical"
    page.window.width = 1000
    page.window.height = 650
    page.window.min_width = 800
    page.window.min_height = 550
    page.window.title_bar_hidden = True

    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#121212"
    page.padding = 0

    # =====================================
    # BARRA PERSONALIZADA DA JANELA
    # =====================================

    def minimizar_janela(e):
        page.window.minimized = True

    def maximizar_janela(e):
        page.window.maximized = not page.window.maximized
        page.update()

    async def fechar_janela(e):
        await page.window.close()

    barra_superior = ft.Container(
        height=46,
        bgcolor="#282433",
        padding=ft.Padding(
            left=12,
            top=0,
            right=6,
            bottom=0
        ),

        content=ft.Row(
            controls=[

                ft.WindowDragArea(
                    expand=True,
                    content=ft.Container(
                        expand=True,
                        alignment=ft.Alignment.CENTER_LEFT,
                        content=ft.Text(
                            "MUSIC PLAYER",
                            color="#FFFFFF",
                            weight=ft.FontWeight.BOLD,
                            size=13
                        )
                    )
                ),

                ft.IconButton(
                    icon=ft.Icons.MINIMIZE,
                    tooltip="Minimizar",
                    icon_color="#C8C2D8",
                    hover_color="#494354",
                    icon_size=18,
                    width=42,
                    height=42,
                    padding=0,
                    on_click=minimizar_janela
                ),

                ft.IconButton(
                    icon=ft.Icons.CROP_SQUARE,
                    tooltip="Maximizar / Restaurar",
                    icon_color="#C8C2D8",
                    hover_color="#494354",
                    icon_size=17,
                    width=42,
                    height=42,
                    padding=0,
                    on_click=maximizar_janela
                ),

                ft.IconButton(
                    icon=ft.Icons.CLOSE,
                    tooltip="Fechar",
                    icon_color="#FF7777",
                    hover_color="#C6283D",
                    icon_size=19,
                    width=42,
                    height=42,
                    padding=0,
                    on_click=fechar_janela
                )

            ],
            spacing=2,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )
    )

    # =====================================
    # ESTADO DO APLICATIVO
    # =====================================

    estado = {
        "musicas": [],
        "fila_playlist": None,
        "playlist_id_atual": None,
        "indice": None,
        "tocando": False,
        "caminho_carregado": None,
        "duracao_ms": 0,
        "posicao_ms": 0,
        "arrastando": False,
        "processando_fim": False,
        "trocando_faixa": False,
        "modo_aleatorio": False,
        "modo_repeticao": "nenhum"
    }

    # =====================================
    # FORMATAR TEMPO
    # =====================================

    def formatar_tempo(milissegundos):

        segundos = max(0, int(milissegundos // 1000))

        horas, restante = divmod(segundos, 3600)
        minutos, segundos = divmod(restante, 60)

        if horas > 0:
            return f"{horas}:{minutos:02d}:{segundos:02d}"

        return f"{minutos:02d}:{segundos:02d}"

    # =====================================
    # MENSAGENS E CONTROLES
    # =====================================

    status = ft.Text(
        "",
        color="#AAAAAA"
    )

    nome_musica = ft.Text(
        "Nenhuma música selecionada",
        max_lines=1
    )

    tempo_atual = ft.Text(
        "00:00",
        size=12,
        color="#AAAAAA"
    )

    tempo_total = ft.Text(
        "00:00",
        size=12,
        color="#AAAAAA"
    )

    lista_musicas = ft.ListView(
        expand=True,
        spacing=5,
        controls=[]
    )

    botao_play = ft.IconButton(
        icon=ft.Icons.PLAY_CIRCLE_FILLED,
        icon_size=40
    )

    botao_aleatorio = ft.IconButton(
        icon=ft.Icons.SHUFFLE,
        tooltip="Reprodução aleatória",
        icon_color="#AAAAAA"
    )

    botao_repetir = ft.IconButton(
        icon=ft.Icons.REPEAT,
        tooltip="Repetição desativada",
        icon_color="#AAAAAA"
    )

    # =====================================
    # MODOS DE REPRODUÇÃO
    # =====================================

    def atualizar_botoes_modo():

        if estado["modo_aleatorio"]:
            botao_aleatorio.icon_color = "#A78BFA"
        else:
            botao_aleatorio.icon_color = "#AAAAAA"

        modo = estado["modo_repeticao"]

        if modo == "nenhum":

            botao_repetir.icon = ft.Icons.REPEAT
            botao_repetir.icon_color = "#AAAAAA"
            botao_repetir.tooltip = "Repetição desativada"

        elif modo == "playlist":

            botao_repetir.icon = ft.Icons.REPEAT
            botao_repetir.icon_color = "#A78BFA"
            botao_repetir.tooltip = "Repetir playlist"

        elif modo == "musica":

            botao_repetir.icon = ft.Icons.REPEAT_ONE
            botao_repetir.icon_color = "#A78BFA"
            botao_repetir.tooltip = "Repetir música"

    def alternar_aleatorio(e):

        estado["modo_aleatorio"] = not estado["modo_aleatorio"]

        atualizar_botoes_modo()
        page.update()

    def alternar_repeticao(e):

        modos = [
            "nenhum",
            "playlist",
            "musica"
        ]

        atual = estado["modo_repeticao"]
        indice = modos.index(atual)

        proximo = (indice + 1) % len(modos)

        estado["modo_repeticao"] = modos[proximo]

        atualizar_botoes_modo()
        page.update()

    botao_aleatorio.on_click = alternar_aleatorio
    botao_repetir.on_click = alternar_repeticao

    # =====================================
    # BARRA DE PROGRESSO
    # =====================================

    def ao_mudar_duracao(e):

        duracao = e.duration.in_milliseconds

        estado["duracao_ms"] = max(0, int(duracao))

        barra_progresso.max = max(
            estado["duracao_ms"],
            1
        )

        barra_progresso.value = 0
        barra_progresso.disabled = duracao <= 0

        tempo_atual.value = "00:00"
        tempo_total.value = formatar_tempo(duracao)

        page.update()

    def ao_mudar_posicao(e):

        posicao = max(0, int(e.position))

        estado["posicao_ms"] = posicao

        if not estado["arrastando"]:

            limite = max(
                estado["duracao_ms"],
                1
            )

            barra_progresso.value = min(
                posicao,
                limite
            )

            tempo_atual.value = formatar_tempo(posicao)

            page.update()

    def iniciar_arrasto(e):

        estado["arrastando"] = True

    def atualizar_arrasto(e):

        posicao = int(e.control.value)

        tempo_atual.value = formatar_tempo(posicao)

        tempo_atual.update()

    async def finalizar_arrasto(e):

        posicao = int(e.control.value)

        estado["arrastando"] = False
        estado["posicao_ms"] = posicao

        try:

            await buscar_trecho(
                audio,
                posicao
            )

            tempo_atual.value = formatar_tempo(posicao)

        except Exception as erro:

            status.value = f"Erro ao avançar música: {erro}"

        page.update()

    barra_progresso = ft.Slider(
        min=0,
        max=1,
        value=0,
        disabled=True,
        expand=True,
        on_change_start=iniciar_arrasto,
        on_change=atualizar_arrasto,
        on_change_end=finalizar_arrasto
    )

    def resetar_progresso():

        estado["duracao_ms"] = 0
        estado["posicao_ms"] = 0

        barra_progresso.max = 1
        barra_progresso.value = 0
        barra_progresso.disabled = True

        tempo_atual.value = "00:00"
        tempo_total.value = "00:00"

        page.update()

    # =====================================
    # ATUALIZAR BIBLIOTECA COM PESQUISA
    # =====================================

    def atualizar_lista_musicas(termo=""):

        estado["musicas"] = listar_musicas()

        termo = (termo or "").strip().casefold()

        musicas_filtradas = [
            (indice, musica)
            for indice, musica in enumerate(estado["musicas"])
            if termo in musica["nome"].casefold()
        ]

        if not estado["musicas"]:

            lista_musicas.controls = [
                ft.Container(
                    padding=25,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.MUSIC_OFF,
                                size=38,
                                color="#A78BFA"
                            ),
                            ft.Text(
                                "Sua biblioteca está vazia",
                                color="#FFFFFF",
                                size=16,
                                weight=ft.FontWeight.BOLD
                            ),
                            ft.Text(
                                "Importe músicas para começar.",
                                color="#B8B3C7",
                                size=13
                            )
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8
                    )
                )
            ]

        elif not musicas_filtradas:

            lista_musicas.controls = [
                ft.Container(
                    padding=25,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.SEARCH_OFF,
                                size=35,
                                color="#A78BFA"
                            ),
                            ft.Text(
                                "Nenhuma música encontrada",
                                color="#FFFFFF",
                                size=15,
                                weight=ft.FontWeight.BOLD
                            ),
                            ft.Text(
                                "Tente pesquisar por outro nome.",
                                color="#B8B3C7",
                                size=13
                            )
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8
                    )
                )
            ]

        else:

            lista_musicas.controls = [

                ft.Container(
                    bgcolor="#332D40",
                    border=ft.Border.all(
                        1,
                        "#494354"
                    ),
                    border_radius=10,
                    padding=5,

                    content=ft.ListTile(

                        leading=ft.Container(
                            width=42,
                            height=42,
                            bgcolor="#49405F",
                            border_radius=9,
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                ft.Icons.MUSIC_NOTE,
                                color="#A78BFA",
                                size=23
                            )
                        ),

                        title=ft.Text(
                            musica["nome"],
                            color="#FFFFFF",
                            weight=ft.FontWeight.BOLD,
                            size=14,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS
                        ),

                        subtitle=ft.Text(
                            f"Importada em: {musica['data_importacao']}",
                            color="#B8B3C7",
                            size=11,
                            max_lines=1
                        ),

                        trailing=ft.Icon(
                            ft.Icons.PLAY_CIRCLE_OUTLINE,
                            color="#A78BFA",
                            size=25
                        ),

                        on_click=lambda e, indice=indice:
                            selecionar_musica(indice)
                    )
                )

                for indice, musica in musicas_filtradas
            ]

    def pesquisar_musicas(e):

        atualizar_lista_musicas(e.control.value or "")
        page.update()

    # =====================================
    # FILA DE REPRODUÇÃO
    # =====================================

    def obter_fila_reproducao():

        if estado["fila_playlist"] is not None:
            return estado["fila_playlist"]

        return estado["musicas"]

    # =====================================
    # INICIAR MÚSICA
    # =====================================

    async def iniciar_musica(indice):

        fila = obter_fila_reproducao()

        if indice < 0 or indice >= len(fila):
            return

        musica = fila[indice]
        caminho = musica["caminho"]

        try:

            if estado["caminho_carregado"] == caminho:

                if estado["tocando"]:
                    return

                await continuar(audio)

            else:

                estado["trocando_faixa"] = True

                resetar_progresso()

                await reproduzir(
                    audio,
                    caminho
                )

                estado["caminho_carregado"] = caminho

                estado["trocando_faixa"] = False

            estado["indice"] = indice
            estado["tocando"] = True

            nome_musica.value = musica["nome"]

            botao_play.icon = ft.Icons.PAUSE_CIRCLE_FILLED

            status.value = ""

        except Exception as erro:

            estado["tocando"] = False
            estado["trocando_faixa"] = False

            botao_play.icon = ft.Icons.PLAY_CIRCLE_FILLED

            status.value = f"Erro ao reproduzir: {erro}"

        page.update()

    # =====================================
    # SELECIONAR MÚSICA
    # =====================================

    async def selecionar_musica(indice):

        estado["fila_playlist"] = None
        estado["playlist_id_atual"] = None

        await iniciar_musica(indice)

    # =====================================
    # REPRODUZIR MÚSICA DA PLAYLIST
    # =====================================

    def reproduzir_musica_playlist(playlist_id, musica_id):

        try:

            fila = listar_musicas_playlist(playlist_id)

            indice = next(
                (
                    i
                    for i, musica in enumerate(fila)
                    if musica["id"] == musica_id
                ),
                None
            )

            if indice is None:

                status.value = "Música não encontrada nessa playlist."
                status.color = "#FF5555"
                page.update()
                return

            estado["fila_playlist"] = fila
            estado["playlist_id_atual"] = playlist_id

            page.run_task(iniciar_musica, indice)

        except Exception as erro:

            status.value = f"Erro ao abrir playlist: {erro}"
            status.color = "#FF5555"
            page.update()

    # =====================================
    # PRÓXIMA MÚSICA
    # =====================================

    async def proxima_musica(e, automatico=False):

        fila = obter_fila_reproducao()
        quantidade = len(fila)

        if quantidade == 0:
            return

        atual = estado["indice"]

        if automatico and estado["modo_repeticao"] == "musica":

            indice = atual

        elif estado["modo_aleatorio"]:

            opcoes = [
                i for i in range(quantidade)
                if i != atual
            ]

            indice = random.choice(opcoes) if opcoes else atual

        else:

            if atual is None:

                indice = 0

            elif atual + 1 < quantidade:

                indice = atual + 1

            elif estado["modo_repeticao"] == "playlist":

                indice = 0

            elif automatico:

                estado["tocando"] = False
                estado["caminho_carregado"] = None

                botao_play.icon = ft.Icons.PLAY_CIRCLE_FILLED

                resetar_progresso()

                status.value = (
                    "Fim da playlist."
                    if estado["fila_playlist"] is not None
                    else "Fim da biblioteca."
                )

                page.update()
                return

            else:

                indice = 0

        await iniciar_musica(indice)

    # =====================================
    # MÚSICA ANTERIOR
    # =====================================

    async def musica_anterior(e):

        fila = obter_fila_reproducao()
        quantidade = len(fila)

        if quantidade == 0:
            return

        if estado["indice"] is None:

            indice = 0

        else:

            indice = (
                estado["indice"] - 1
            ) % quantidade

        await iniciar_musica(indice)

    # =====================================
    # DETECTAR FIM DA MÚSICA
    # =====================================

    async def ao_mudar_estado(e):

        if e.state != fta.AudioState.COMPLETED:
            return

        if estado["processando_fim"]:
            return

        if estado["trocando_faixa"]:
            return

        estado["processando_fim"] = True
        estado["tocando"] = False

        estado["caminho_carregado"] = None

        try:

            await proxima_musica(
                None,
                automatico=True
            )

        finally:

            estado["processando_fim"] = False

    # =====================================
    # CRIAR SERVIÇO DE ÁUDIO
    # =====================================

    audio = criar_reprodutor(
        ao_mudar_duracao,
        ao_mudar_posicao,
        ao_mudar_estado
    )

    page.services.append(audio)

    # =====================================
    # SELETOR DE ARQUIVOS
    # =====================================

    file_picker = ft.FilePicker()
    page.services.append(file_picker)

    # =====================================
    # PLAY / PAUSE
    # =====================================

    async def alternar_reproducao(e):

        if not obter_fila_reproducao():

            status.value = "Importe uma música primeiro."
            page.update()
            return

        if estado["indice"] is None:

            await iniciar_musica(0)
            return

        try:

            if estado["tocando"]:

                await pausar(audio)

                estado["tocando"] = False

                botao_play.icon = ft.Icons.PLAY_CIRCLE_FILLED

            else:

                await iniciar_musica(
                    estado["indice"]
                )

                return

        except Exception as erro:

            status.value = f"Erro no reprodutor: {erro}"

        page.update()

    botao_play.on_click = alternar_reproducao

    # =====================================
    # CONTROLE DE VOLUME
    # =====================================

    def controlar_volume(e):

        alterar_volume(
            audio,
            float(e.control.value)
        )

    # =====================================
    # ADICIONAR MÚSICA À PLAYLIST
    # =====================================

    def fechar_dialogo_playlist(e):

        dialogo_playlist.open = False
        page.update()

    def confirmar_adicao_playlist(playlist):

        indice = estado["indice"]

        fila = obter_fila_reproducao()

        if indice is None or indice >= len(fila):

            status.value = "Nenhuma música selecionada."
            status.color = "#FF5555"
            dialogo_playlist.open = False
            page.update()
            return

        musica = fila[indice]

        try:

            adicionar_musica(
                playlist["id"],
                musica["id"]
            )

            status.value = (
                f'"{musica["nome"]}" adicionada à playlist '
                f'"{playlist["nome"]}".'
            )
            status.color = "#A78BFA"

        except ValueError as erro:

            status.value = str(erro)
            status.color = "#FF5555"

        except Exception as erro:

            status.value = f"Erro ao adicionar música: {erro}"
            status.color = "#FF5555"

        dialogo_playlist.open = False
        page.update()

    def abrir_dialogo_playlist(e):

        indice = estado["indice"]

        fila = obter_fila_reproducao()

        if indice is None or indice >= len(fila):

            status.value = "Selecione uma música antes de adicionar à playlist."
            status.color = "#FF5555"
            page.update()
            return

        playlists = listar_playlists()

        if not playlists:

            controles = [
                ft.Text(
                    "Você ainda não criou nenhuma playlist."
                )
            ]

        else:

            controles = [
                ft.TextButton(
                    playlist["nome"],
                    icon=ft.Icons.QUEUE_MUSIC,
                    on_click=lambda e, p=playlist:
                        confirmar_adicao_playlist(p)
                )
                for playlist in playlists
            ]

        dialogo_playlist.content = ft.Column(
            controls=controles,
            tight=True,
            scroll=ft.ScrollMode.AUTO
        )

        dialogo_playlist.open = True
        page.update()

    dialogo_playlist = ft.AlertDialog(
        modal=True,
        title=ft.Text("Adicionar à playlist"),
        content=ft.Column([], tight=True),
        actions=[
            ft.TextButton(
                "Fechar",
                on_click=fechar_dialogo_playlist
            )
        ]
    )

    page.overlay.append(dialogo_playlist)

    botao_adicionar_playlist = ft.IconButton(
        icon=ft.Icons.PLAYLIST_ADD,
        tooltip="Adicionar música à playlist",
        icon_color="#AAAAAA",
        on_click=abrir_dialogo_playlist
    )

    # =====================================
    # BARRA INFERIOR DO REPRODUTOR
    # =====================================

    controles_reprodutor = ft.Container(
        height=120,
        bgcolor="#282433",
        padding=15,

        content=ft.Column(
            controls=[

                ft.Row(
                    controls=[

                        ft.Container(
                            width=260,
                            content=nome_musica
                        ),

                        ft.Row(
                            controls=[

                                botao_aleatorio,

                                ft.IconButton(
                                    icon=ft.Icons.SKIP_PREVIOUS,
                                    on_click=musica_anterior
                                ),

                                botao_play,

                                ft.IconButton(
                                    icon=ft.Icons.SKIP_NEXT,
                                    on_click=proxima_musica
                                ),

                                botao_repetir,

                                botao_adicionar_playlist

                            ],
                            spacing=5
                        ),

                        ft.Row(
                            controls=[

                                ft.Icon(
                                    ft.Icons.VOLUME_UP
                                ),

                                ft.Slider(
                                    min=0,
                                    max=1,
                                    value=0.7,
                                    width=120,
                                    on_change=controlar_volume
                                )

                            ],
                            spacing=5
                        )

                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN
                ),

                ft.Row(
                    controls=[

                        tempo_atual,

                        ft.Container(
                            content=barra_progresso,
                            expand=True
                        ),

                        tempo_total

                    ],
                    spacing=10
                )

            ],
            spacing=0
        )
    )

    # =====================================
    # IMPORTAR ARQUIVOS MP3
    # =====================================

    async def selecionar_musicas(e):

        arquivos = await file_picker.pick_files(
            dialog_title="Selecione suas músicas",
            allow_multiple=True,
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["mp3"],
            with_data=True
        )

        if not arquivos:

            status.value = "Nenhuma música selecionada."
            page.update()
            return

        try:

            importadas = importar_musicas(arquivos)

            atualizar_lista_musicas()

            status.value = (
                f"{len(importadas)} música(s) importada(s)!"
                if importadas
                else "Nenhum MP3 foi importado."
            )

        except Exception as erro:

            status.value = f"Erro ao importar: {erro}"

        page.update()

    # =====================================
    # IMPORTAR PASTA
    # =====================================

    async def selecionar_pasta(e):

        caminho = await file_picker.get_directory_path(
            dialog_title="Selecione a pasta de músicas"
        )

        if not caminho:

            status.value = "Nenhuma pasta selecionada."
            page.update()
            return

        try:

            importadas = importar_pasta(caminho)

            atualizar_lista_musicas()

            status.value = (
                f"{len(importadas)} música(s) importada(s)!"
                if importadas
                else "Nenhum MP3 encontrado nessa pasta."
            )

        except Exception as erro:

            status.value = f"Erro ao importar: {erro}"

        page.update()

    # =====================================
    # PAINEL DA TELA INICIAL
    # =====================================

    def criar_painel_inicio():

        FUNDO_CARD = "#282433"
        DESTAQUE = "#A78BFA"
        TEXTO = "#FFFFFF"
        SECUNDARIO = "#B8B3C7"

        # Buscar dados do banco
        musicas = listar_musicas()
        playlists = listar_playlists()

        estado["musicas"] = musicas

        # Músicas mais recentes primeiro
        musicas_ordenadas = sorted(
            enumerate(musicas),
            key=lambda item: item[1]["id"],
            reverse=True
        )

        musicas_recentes = musicas_ordenadas[:4]
        playlists_recentes = playlists[:4]

        # -------------------------
        # CARTÃO DE MÚSICAS
        # -------------------------

        cartao_musicas = ft.Container(
            expand=True,
            padding=20,
            bgcolor=FUNDO_CARD,
            border_radius=12,

            content=ft.Column(
                controls=[
                    ft.Icon(
                        ft.Icons.MUSIC_NOTE,
                        color=DESTAQUE,
                        size=28
                    ),

                    ft.Text(
                        str(len(musicas)),
                        size=25,
                        weight=ft.FontWeight.BOLD,
                        color=TEXTO
                    ),

                    ft.Text(
                        "Músicas na biblioteca",
                        color=SECUNDARIO,
                        size=12
                    )
                ],
                spacing=8
            )
        )

        # -------------------------
        # CARTÃO DE PLAYLISTS
        # -------------------------

        cartao_playlists = ft.Container(
            expand=True,
            padding=20,
            bgcolor=FUNDO_CARD,
            border_radius=12,

            content=ft.Column(
                controls=[
                    ft.Icon(
                        ft.Icons.PLAYLIST_PLAY,
                        color=DESTAQUE,
                        size=28
                    ),

                    ft.Text(
                        str(len(playlists)),
                        size=25,
                        weight=ft.FontWeight.BOLD,
                        color=TEXTO
                    ),

                    ft.Text(
                        "Playlists criadas",
                        color=SECUNDARIO,
                        size=12
                    )
                ],
                spacing=8
            )
        )

        # -------------------------
        # MÚSICAS RECENTES
        # -------------------------

        controles_recentes = []

        for indice, musica in musicas_recentes:

            controles_recentes.append(
                ft.Container(
                    padding=12,
                    bgcolor=FUNDO_CARD,
                    border_radius=10,

                    on_click=lambda e, i=indice:
                        page.run_task(selecionar_musica, i),

                    content=ft.Row(
                        controls=[

                            ft.Container(
                                width=42,
                                height=42,
                                bgcolor="#49405F",
                                border_radius=9,
                                alignment=ft.Alignment.CENTER,

                                content=ft.Icon(
                                    ft.Icons.MUSIC_NOTE,
                                    color=DESTAQUE
                                )
                            ),

                            ft.Column(
                                controls=[

                                    ft.Text(
                                        musica["nome"],
                                        color=TEXTO,
                                        weight=ft.FontWeight.BOLD,
                                        max_lines=1,
                                        overflow=ft.TextOverflow.ELLIPSIS
                                    ),

                                    ft.Text(
                                        "Clique para reproduzir",
                                        color=SECUNDARIO,
                                        size=11
                                    )

                                ],
                                spacing=4,
                                expand=True
                            ),

                            ft.Icon(
                                ft.Icons.PLAY_CIRCLE_OUTLINE,
                                color=DESTAQUE,
                                size=25
                            )

                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER
                    )
                )
            )

        if not controles_recentes:

            controles_recentes.append(
                ft.Container(
                    padding=20,
                    bgcolor=FUNDO_CARD,
                    border_radius=10,

                    content=ft.Text(
                        "Sua biblioteca ainda está vazia. "
                        "Importe músicas para começar!",
                        color=SECUNDARIO
                    )
                )
            )

        # -------------------------
        # PLAYLISTS EM DESTAQUE
        # -------------------------

        controles_playlists = []

        for playlist in playlists_recentes:

            controles_playlists.append(
                ft.Container(
                    padding=15,
                    bgcolor=FUNDO_CARD,
                    border_radius=10,

                    on_click=lambda e: navegar("playlists"),

                    content=ft.Row(
                        controls=[

                            ft.Container(
                                width=42,
                                height=42,
                                bgcolor="#49405F",
                                border_radius=9,
                                alignment=ft.Alignment.CENTER,

                                content=ft.Icon(
                                    ft.Icons.QUEUE_MUSIC,
                                    color=DESTAQUE
                                )
                            ),

                            ft.Text(
                                playlist["nome"],
                                color=TEXTO,
                                weight=ft.FontWeight.BOLD,
                                expand=True,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS
                            ),

                            ft.Icon(
                                ft.Icons.ARROW_FORWARD_IOS,
                                color=SECUNDARIO,
                                size=16
                            )

                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER
                    )
                )
            )

        if not controles_playlists:

            controles_playlists.append(
                ft.Container(
                    padding=20,
                    bgcolor=FUNDO_CARD,
                    border_radius=10,

                    content=ft.Text(
                        "Você ainda não criou playlists.",
                        color=SECUNDARIO
                    )
                )
            )

        # -------------------------
        # MONTAR PAINEL
        # -------------------------

        return ft.Container(
            expand=True,
            padding=30,

            content=ft.Column(
                controls=[

                    ft.Text(
                        "Bem-vindo ao Music Player",
                        size=27,
                        weight=ft.FontWeight.BOLD,
                        color=TEXTO
                    ),

                    ft.Text(
                        "Sua música, do seu jeito.",
                        size=14,
                        color=SECUNDARIO
                    ),

                    ft.Container(height=10),

                    # Resumo
                    ft.Row(
                        controls=[
                            cartao_musicas,
                            cartao_playlists
                        ],
                        spacing=15
                    ),

                    ft.Container(height=10),

                    # Músicas recentes
                    ft.Row(
                        controls=[

                            ft.Text(
                                "Músicas recentes",
                                size=19,
                                weight=ft.FontWeight.BOLD,
                                color=TEXTO
                            ),

                            ft.Container(expand=True),

                            ft.TextButton(
                                "Ver biblioteca",
                                on_click=lambda e: navegar("biblioteca"),
                                style=ft.ButtonStyle(
                                    color=DESTAQUE
                                )
                            )

                        ]
                    ),

                    ft.Column(
                        controls=controles_recentes,
                        spacing=8
                    ),

                    ft.Container(height=10),

                    # Playlists
                    ft.Row(
                        controls=[

                            ft.Text(
                                "Suas playlists",
                                size=19,
                                weight=ft.FontWeight.BOLD,
                                color=TEXTO
                            ),

                            ft.Container(expand=True),

                            ft.TextButton(
                                "Ver todas",
                                on_click=lambda e: navegar("playlists"),
                                style=ft.ButtonStyle(
                                    color=DESTAQUE
                                )
                            )

                        ]
                    ),

                    ft.Column(
                        controls=controles_playlists,
                        spacing=8
                    )

                ],
                spacing=10,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

    # =====================================
    # NAVEGAÇÃO
    # =====================================

    def navegar(tela):

        if tela == "inicio":

            conteudo = criar_painel_inicio()

        elif tela == "biblioteca":

            atualizar_lista_musicas()

            conteudo = criar_biblioteca(
                selecionar_musicas,
                selecionar_pasta,
                status,
                lista_musicas,
                pesquisar_musicas
            )

        elif tela == "playlists":

            conteudo = criar_playlists(
                page,
                reproduzir_musica_playlist
            )

        else:
            return

        page.controls.clear()

        page.add(
            ft.Column(
                controls=[
                    barra_superior,

                    criar_home(
                        conteudo,
                        navegar,
                        controles_reprodutor
                    )
                ],
                spacing=0,
                expand=True
            )
        )

        page.update()

    # =====================================
    # ABRIR PÁGINA INICIAL
    # =====================================

    navegar("inicio")


ft.run(main)
