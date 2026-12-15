
import flet as ft


def criar_playlists():

    return ft.Container(
        expand=True,
        padding=30,
        content=ft.Column(
            controls=[
                ft.Text(
                    "Minhas Playlists",
                    size=30,
                    weight=ft.FontWeight.BOLD
                ),

                ft.Text(
                    "Suas listas de reprodução aparecerão aqui."
                ),

                ft.Button(
                    "Criar Playlist",
                    icon=ft.Icons.ADD
                )
            ],
            spacing=20
        )
    )
