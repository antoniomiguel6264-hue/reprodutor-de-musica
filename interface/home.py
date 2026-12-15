
import flet as ft


def criar_home(conteudo, navegar, controles_reprodutor):

    # Menu lateral
    menu = ft.Container(
        width=210,
        bgcolor="#181818",
        padding=20,

        content=ft.Column(
            controls=[

                ft.Text(
                    "MUSIC PLAYER",
                    size=20,
                    weight=ft.FontWeight.BOLD
                ),

                ft.Divider(color="#333333"),

                ft.TextButton(
                    "Início",
                    icon=ft.Icons.HOME_OUTLINED,
                    on_click=lambda e: navegar("inicio")
                ),

                ft.TextButton(
                    "Biblioteca",
                    icon=ft.Icons.LIBRARY_MUSIC,
                    on_click=lambda e: navegar("biblioteca")
                ),

                ft.TextButton(
                    "Playlists",
                    icon=ft.Icons.PLAYLIST_PLAY,
                    on_click=lambda e: navegar("playlists")
                )

            ],
            spacing=20
        )
    )

    # Estrutura principal
    return ft.Container(
        expand=True,

        content=ft.Column(
            controls=[

                # Menu e conteúdo central
                ft.Row(
                    controls=[
                        menu,
                        conteudo
                    ],
                    expand=True,
                    spacing=0
                ),

                # Barra de reprodução
                controles_reprodutor

            ],
            spacing=0
        )
    )
