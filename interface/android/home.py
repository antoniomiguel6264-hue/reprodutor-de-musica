
import flet as ft

from interface.android.estilo import (
    CARD, DESTAQUE, TEXTO_SECUNDARIO, criar_cartao, criar_icone_musica,
)


def criar_inicio(musicas, on_tocar, on_biblioteca, on_playlists, on_importar, largura=390):
    """Monta a tela inicial Android com dados reais da biblioteca."""
    SECUNDARIO = TEXTO_SECUNDARIO

    recentes = list(reversed(musicas[-5:]))

    def cartao_musica(musica):
        return ft.Container(
            content=criar_cartao(
                ft.Row(controls=[
                    criar_icone_musica(42),
                    ft.Column(controls=[
                        ft.Text(
                            musica.get("nome", "Música sem nome"),
                            weight=ft.FontWeight.BOLD,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS
                        ),
                        ft.Text("Toque para reproduzir", size=11, color=SECUNDARIO),
                    ], spacing=3, expand=True),
                    ft.IconButton(
                        icon=ft.Icons.PLAY_ARROW,
                        icon_color=DESTAQUE,
                        on_click=lambda e, m=musica: on_tocar(m)
                    ),
                ]),
                padding=12,
            ),
            on_click=lambda e, m=musica: on_tocar(m),
        )

    if recentes:
        secao_musicas = ft.Column(
            controls=[cartao_musica(m) for m in recentes],
            spacing=8
        )
    else:
        secao_musicas = ft.Container(
            bgcolor=CARD,
            border_radius=14,
            padding=18,
            content=ft.Column(
                controls=[
                    ft.Icon(
                        ft.Icons.LIBRARY_MUSIC_OUTLINED,
                        color=DESTAQUE,
                        size=34
                    ),
                    ft.Text(
                        "Sua biblioteca ainda está vazia",
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        "Importe arquivos MP3 para começar.",
                        color=SECUNDARIO,
                        size=12
                    ),
                    ft.Button(
                        content="Importar músicas",
                        icon=ft.Icons.ADD,
                        on_click=on_importar,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=9
            ),
        )

    return ft.Column(
        controls=[
            ft.Container(
                bgcolor=CARD,
                border_radius=18,
                padding=20,
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Sua música,\nsempre com você!",
                            size=24 if largura < 400 else 27,
                            weight=ft.FontWeight.BOLD
                        ),
                        ft.Text(
                            "Sua biblioteca musical em um só lugar.",
                            color=SECUNDARIO,
                            size=13
                        ),
                        ft.Text(
                            f"{len(musicas)} música(s) na biblioteca",
                            color=DESTAQUE,
                            size=12,
                            weight=ft.FontWeight.BOLD
                        ),
                    ],
                    spacing=9
                )
            ),
            ft.Row(
                controls=[
                    ft.Text(
                        "Músicas recentes",
                        size=17,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.TextButton(
                        "Ver todas",
                        on_click=lambda e: on_biblioteca()
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            ),
            secao_musicas,
            ft.Text(
                "Suas playlists",
                size=17,
                weight=ft.FontWeight.BOLD
            ),
            ft.Container(
                bgcolor=CARD,
                border_radius=14,
                padding=15,
                content=ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.QUEUE_MUSIC,
                            color=DESTAQUE,
                            size=27
                        ),
                        ft.Text(
                            "Organize suas músicas em playlists.",
                            color=SECUNDARIO,
                            size=12,
                            expand=True
                        ),
                        ft.IconButton(
                            icon=ft.Icons.ARROW_FORWARD,
                            icon_color=DESTAQUE,
                            on_click=lambda e: on_playlists()
                        ),
                    ]
                )
            ),
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
