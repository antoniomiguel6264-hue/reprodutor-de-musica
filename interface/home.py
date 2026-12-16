
import flet as ft


def criar_home(conteudo, navegar, controles_reprodutor):

    # -------------------------
    # CORES - NOITE VIOLETA
    # -------------------------

    FUNDO = "#121212"
    SUPERFICIE = "#282433"
    DESTAQUE = "#A78BFA"
    TEXTO = "#FFFFFF"
    TEXTO_SECUNDARIO = "#B8B3C7"
    BORDA = "#494354"

    # -------------------------
    # MENU LATERAL
    # -------------------------

    logo = ft.Container(
        padding=ft.Padding(
            left=5,
            top=15,
            right=5,
            bottom=20
        ),
        content=ft.Row(
            controls=[
                ft.Container(
                    width=42,
                    height=42,
                    bgcolor="#393149",
                    border_radius=12,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        ft.Icons.GRAPHIC_EQ,
                        color=DESTAQUE,
                        size=25
                    )
                ),

                ft.Column(
                    controls=[
                        ft.Text(
                            "MUSIC",
                            size=17,
                            weight=ft.FontWeight.BOLD,
                            color=TEXTO
                        ),
                        ft.Text(
                            "PLAYER",
                            size=11,
                            weight=ft.FontWeight.BOLD,
                            color=DESTAQUE
                        )
                    ],
                    spacing=0
                )
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )
    )

    titulo_menu = ft.Container(
        padding=ft.Padding(
            left=10,
            top=10,
            right=0,
            bottom=5
        ),
        content=ft.Text(
            "MENU PRINCIPAL",
            size=10,
            weight=ft.FontWeight.BOLD,
            color=TEXTO_SECUNDARIO
        )
    )

    botao_inicio = ft.TextButton(
        "Início",
        icon=ft.Icons.HOME_OUTLINED,
        style=ft.ButtonStyle(
            color=TEXTO,
            padding=15
        ),
        on_click=lambda e: navegar("inicio")
    )

    botao_biblioteca = ft.TextButton(
        "Biblioteca",
        icon=ft.Icons.LIBRARY_MUSIC,
        style=ft.ButtonStyle(
            color=TEXTO,
            padding=15
        ),
        on_click=lambda e: navegar("biblioteca")
    )

    botao_playlists = ft.TextButton(
        "Playlists",
        icon=ft.Icons.PLAYLIST_PLAY,
        style=ft.ButtonStyle(
            color=TEXTO,
            padding=15
        ),
        on_click=lambda e: navegar("playlists")
    )

    menu = ft.Container(
        width=220,
        bgcolor=SUPERFICIE,
        padding=15,

        content=ft.Column(
            controls=[

                logo,

                ft.Divider(
                    color=BORDA,
                    height=1
                ),

                titulo_menu,

                botao_inicio,
                botao_biblioteca,
                botao_playlists,

                ft.Container(
                    expand=True
                ),

                ft.Divider(color=BORDA),

                ft.Container(
                    padding=10,
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                "MUSIC PLAYER",
                                size=11,
                                weight=ft.FontWeight.BOLD,
                                color=DESTAQUE
                            ),
                            ft.Text(
                                "Sua música, do seu jeito.",
                                size=10,
                                color=TEXTO_SECUNDARIO
                            )
                        ],
                        spacing=5
                    )
                )

            ],
            spacing=12,
            expand=True
        )
    )

    # -------------------------
    # ÁREA CENTRAL
    # -------------------------

    area_conteudo = ft.Container(
        expand=True,
        bgcolor=FUNDO,
        padding=0,
        content=conteudo
    )

    # -------------------------
    # ESTRUTURA PRINCIPAL
    # -------------------------

    return ft.Container(
        expand=True,
        bgcolor=FUNDO,

        content=ft.Column(
            controls=[

                # Menu lateral e conteúdo
                ft.Row(
                    controls=[
                        menu,
                        area_conteudo
                    ],
                    expand=True,
                    spacing=0,
                    vertical_alignment=ft.CrossAxisAlignment.STRETCH
                ),

                # Player inferior
                controles_reprodutor

            ],
            spacing=0,
            expand=True
        )
    )
