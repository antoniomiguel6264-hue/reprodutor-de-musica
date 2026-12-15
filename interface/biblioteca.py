
import flet as ft


def criar_biblioteca(
    selecionar_musicas,
    selecionar_pasta,
    status,
    lista_musicas
):

    return ft.Container(
        expand=True,
        padding=30,

        content=ft.Column(
            controls=[

                ft.Text(
                    "Minha Biblioteca",
                    size=30,
                    weight=ft.FontWeight.BOLD
                ),

                ft.Text(
                    "Suas músicas importadas.",
                    color="#AAAAAA"
                ),

                # Botões de importação
                ft.Row(
                    controls=[

                        ft.Button(
                            "Selecionar músicas",
                            icon=ft.Icons.AUDIO_FILE,
                            on_click=selecionar_musicas
                        ),

                        ft.Button(
                            "Importar pasta",
                            icon=ft.Icons.FOLDER_OPEN,
                            on_click=selecionar_pasta
                        )

                    ],
                    wrap=True
                ),

                status,

                ft.Divider(color="#333333"),

                ft.Text(
                    "Músicas disponíveis",
                    size=20,
                    weight=ft.FontWeight.BOLD
                ),

                # Lista das músicas cadastradas
                ft.Container(
                    expand=True,
                    content=lista_musicas
                )

            ],
            spacing=20,
            expand=True
        )
    )
