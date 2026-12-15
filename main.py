
import flet as ft

# Telas
from interface.home import criar_home
from interface.biblioteca import criar_biblioteca
from interface.playlists import criar_playlists

# Importação de músicas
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
    alterar_volume
)

# Banco de dados
from database.conexao import criar_tabela
from models.musica import listar_musicas


def main(page: ft.Page):

    # Criar banco e tabela
    criar_tabela()

    # Configurações da janela
    page.title = "Reprodutor Musical"
    page.window.width = 1000
    page.window.height = 650
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#121212"
    page.padding = 0

    # Serviço de áudio
    audio = criar_reprodutor()
    page.services.append(audio)

    # Seletor de arquivos
    file_picker = ft.FilePicker()
    page.services.append(file_picker)

    # Estado do reprodutor
    estado = {
        "musicas": [],
        "indice": None,
        "tocando": False,
        "caminho_carregado": None
    }

    # Mensagens
    status = ft.Text(
        "",
        color="#AAAAAA"
    )

    # Nome da música atual
    nome_musica = ft.Text(
        "Nenhuma música selecionada",
        max_lines=1
    )

    # Lista visual da biblioteca
    lista_musicas = ft.ListView(
        expand=True,
        spacing=5,
        controls=[]
    )

    # Botão de reprodução
    botao_play = None

    # Atualizar a lista de músicas
    def atualizar_lista_musicas():

        estado["musicas"] = listar_musicas()

        if not estado["musicas"]:

            lista_musicas.controls = [
                ft.Text(
                    "Nenhuma música importada ainda.",
                    color="#AAAAAA"
                )
            ]

        else:

            lista_musicas.controls = [

                ft.ListTile(
                    leading=ft.Icon(
                        ft.Icons.MUSIC_NOTE
                    ),

                    title=musica["nome"],

                    subtitle=(
                        f"Importada em: "
                        f"{musica['data_importacao']}"
                    ),

                    on_click=lambda e, indice=indice:
                        selecionar_musica(indice)
                )

                for indice, musica in enumerate(
                    estado["musicas"]
                )
            ]

    # Iniciar uma música pelo índice
    async def iniciar_musica(indice):

        if indice < 0 or indice >= len(estado["musicas"]):
            return

        musica = estado["musicas"][indice]

        try:

            caminho = musica["caminho"]

            if estado["caminho_carregado"] == caminho:

                if estado["tocando"]:
                    return

                await continuar(audio)

            else:

                await reproduzir(audio, caminho)

                estado["caminho_carregado"] = caminho

            estado["indice"] = indice
            estado["tocando"] = True

            nome_musica.value = musica["nome"]
            botao_play.icon = ft.Icons.PAUSE_CIRCLE_FILLED

            status.value = ""

        except Exception as erro:

            estado["tocando"] = False
            status.value = f"Erro ao reproduzir: {erro}"

            botao_play.icon = ft.Icons.PLAY_CIRCLE_FILLED

        page.update()

    # Selecionar música na biblioteca
    async def selecionar_musica(indice):

        await iniciar_musica(indice)

    # Alternar entre Play e Pause
    async def alternar_reproducao(e):

        if not estado["musicas"]:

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

                await iniciar_musica(estado["indice"])
                return

        except Exception as erro:

            status.value = f"Erro no reprodutor: {erro}"

        page.update()

    # Próxima música
    async def proxima_musica(e):

        quantidade = len(estado["musicas"])

        if quantidade == 0:
            return

        if estado["indice"] is None:
            indice = 0
        else:
            indice = (estado["indice"] + 1) % quantidade

        await iniciar_musica(indice)

    # Música anterior
    async def musica_anterior(e):

        quantidade = len(estado["musicas"])

        if quantidade == 0:
            return

        if estado["indice"] is None:
            indice = 0
        else:
            indice = (estado["indice"] - 1) % quantidade

        await iniciar_musica(indice)

    # Controle de volume
    def controlar_volume(e):

        volume = float(e.control.value)

        alterar_volume(audio, volume)

    # Criar botão Play/Pause
    botao_play = ft.IconButton(
        icon=ft.Icons.PLAY_CIRCLE_FILLED,
        icon_size=40,
        on_click=alternar_reproducao
    )

    # Barra inferior do reprodutor
    controles_reprodutor = ft.Container(
        height=90,
        bgcolor="#202020",
        padding=15,

        content=ft.Row(
            controls=[

                ft.Container(
                    width=260,
                    content=nome_musica
                ),

                ft.Row(
                    controls=[

                        ft.IconButton(
                            icon=ft.Icons.SKIP_PREVIOUS,
                            on_click=musica_anterior
                        ),

                        botao_play,

                        ft.IconButton(
                            icon=ft.Icons.SKIP_NEXT,
                            on_click=proxima_musica
                        )

                    ],
                    spacing=15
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
        )
    )

    # Selecionar arquivos MP3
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

    # Selecionar pasta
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

    # Navegação
    def navegar(tela):

        if tela == "inicio":

            conteudo = ft.Container(
                expand=True,
                padding=30,

                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Início",
                            size=30,
                            weight=ft.FontWeight.BOLD
                        ),

                        ft.Text(
                            "Bem-vindo ao seu reprodutor musical!"
                        )
                    ]
                )
            )

        elif tela == "biblioteca":

            atualizar_lista_musicas()

            conteudo = criar_biblioteca(
                selecionar_musicas,
                selecionar_pasta,
                status,
                lista_musicas
            )

        elif tela == "playlists":

            conteudo = criar_playlists()

        else:
            return

        page.controls.clear()

        page.add(
            criar_home(
                conteudo,
                navegar,
                controles_reprodutor
            )
        )

        page.update()

    # Abrir tela inicial
    navegar("inicio")


ft.run(main)
