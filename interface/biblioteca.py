
import flet as ft


def criar_biblioteca(
    selecionar_musicas,
    selecionar_pasta,
    status,
    lista_musicas,
    pesquisar_musicas
):

    # =====================================
    # CORES NOITE VIOLETA
    # =====================================

    FUNDO = "#121212"
    SUPERFICIE = "#282433"
    DESTAQUE = "#A78BFA"
    TEXTO = "#FFFFFF"
    TEXTO_SECUNDARIO = "#B8B3C7"
    BORDA = "#494354"

    # =====================================
    # CAMPO DE PESQUISA
    # =====================================

    campo_pesquisa = ft.TextField(
        hint_text="Pesquisar música pelo nome...",
        prefix_icon=ft.Icons.SEARCH,
        on_change=pesquisar_musicas,
        expand=True,
        border_radius=12,
        bgcolor=SUPERFICIE,
        color=TEXTO,
        cursor_color=DESTAQUE,
        focused_border_color=DESTAQUE,
        border_color=BORDA,
        height=50,
        text_size=14
    )

    # =====================================
    # BOTÃO SELECIONAR MÚSICAS
    # =====================================

    botao_musicas = ft.Button(
        "Selecionar músicas",
        icon=ft.Icons.AUDIO_FILE,
        on_click=selecionar_musicas,
        style=ft.ButtonStyle(
            bgcolor=DESTAQUE,
            color="#121212",
            shape=ft.RoundedRectangleBorder(radius=10)
        )
    )

    # =====================================
    # BOTÃO IMPORTAR PASTA
    # =====================================

    botao_pasta = ft.Button(
        "Importar pasta",
        icon=ft.Icons.FOLDER_OPEN,
        on_click=selecionar_pasta,
        style=ft.ButtonStyle(
            bgcolor=SUPERFICIE,
            color=TEXTO,
            shape=ft.RoundedRectangleBorder(radius=10)
        )
    )

    # =====================================
    # CABEÇALHO
    # =====================================

    cabecalho = ft.Column(
        controls=[
            ft.Text(
                "Minha Biblioteca",
                size=30,
                weight=ft.FontWeight.BOLD,
                color=TEXTO
            ),

            ft.Text(
                "Organize e encontre suas músicas favoritas.",
                size=14,
                color=TEXTO_SECUNDARIO
            )
        ],
        spacing=5
    )

    # =====================================
    # ÁREA DE IMPORTAÇÃO
    # =====================================

    area_importacao = ft.Container(
        bgcolor=SUPERFICIE,
        border_radius=14,
        padding=18,

        content=ft.Column(
            controls=[
                ft.Text(
                    "Adicionar músicas",
                    size=17,
                    weight=ft.FontWeight.BOLD,
                    color=TEXTO
                ),

                ft.Text(
                    "Importe arquivos MP3 ou uma pasta inteira.",
                    size=12,
                    color=TEXTO_SECUNDARIO
                ),

                ft.Row(
                    controls=[
                        botao_musicas,
                        botao_pasta
                    ],
                    wrap=True,
                    spacing=10
                )
            ],
            spacing=12
        )
    )

    # =====================================
    # ÁREA DA BIBLIOTECA
    # =====================================

    area_biblioteca = ft.Container(
        expand=True,
        bgcolor=SUPERFICIE,
        border_radius=14,
        padding=18,

        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.LIBRARY_MUSIC,
                            color=DESTAQUE,
                            size=23
                        ),

                        ft.Text(
                            "Músicas disponíveis",
                            size=19,
                            weight=ft.FontWeight.BOLD,
                            color=TEXTO
                        )
                    ],
                    spacing=10
                ),

                campo_pesquisa,

                ft.Container(
                    expand=True,
                    content=lista_musicas
                )
            ],
            spacing=15,
            expand=True
        )
    )

    # =====================================
    # TELA PRINCIPAL
    # =====================================

    return ft.Container(
        expand=True,
        padding=25,
        bgcolor=FUNDO,

        content=ft.Column(
            controls=[
                cabecalho,

                area_importacao,

                status,

                area_biblioteca
            ],
            spacing=18,
            expand=True
        )
    )
