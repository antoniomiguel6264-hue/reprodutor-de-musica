import flet as ft

from models.musica import listar_musicas
from interface.android.estilo import (
    CARD, DESTAQUE, TEXTO, TEXTO_SECUNDARIO, criar_icone_musica,
)


OPCOES_ORDENACAO = [
    ft.DropdownOption(key="nome_az", text="Nome (A–Z)"),
    ft.DropdownOption(key="nome_za", text="Nome (Z–A)"),
    ft.DropdownOption(key="data_nova", text="Importação: mais recente"),
    ft.DropdownOption(key="data_antiga", text="Importação: mais antiga"),
]


def _ordenar_musicas(musicas, criterio):
    if criterio == "nome_za":
        return sorted(
            musicas,
            key=lambda musica: str(musica.get("nome", "")).casefold(),
            reverse=True,
        )

    if criterio == "data_nova":
        return sorted(
            musicas,
            key=lambda musica: str(musica.get("data_importacao", "")),
            reverse=True,
        )

    if criterio == "data_antiga":
        return sorted(
            musicas,
            key=lambda musica: str(musica.get("data_importacao", "")),
        )

    return sorted(
        musicas,
        key=lambda musica: str(musica.get("nome", "")).casefold(),
    )


def criar_biblioteca(on_importar, on_importar_pasta, on_tocar):
    musicas = listar_musicas()
    criterio_atual = {"valor": "nome_az"}

    texto_quantidade = ft.Text(
        f"{len(musicas)} música(s)",
        color=DESTAQUE,
        size=12,
        weight=ft.FontWeight.BOLD,
    )

    lista_musicas = ft.Column(spacing=9, expand=True)

    def preencher_lista(atualizar_interface=False):
        lista_musicas.controls.clear()
        ordenadas = _ordenar_musicas(musicas, criterio_atual["valor"])

        if not ordenadas:
            lista_musicas.controls.append(
                ft.Container(
                    bgcolor=CARD,
                    border_radius=16,
                    padding=22,
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.Icons.LIBRARY_MUSIC, color=DESTAQUE, size=42),
                            ft.Text(
                                "Sua biblioteca está vazia",
                                weight=ft.FontWeight.BOLD,
                                size=15,
                                color=TEXTO,
                            ),
                            ft.Text(
                                "Toque em Arquivos ou Pasta para adicionar músicas MP3.",
                                color=TEXTO_SECUNDARIO,
                                text_align=ft.TextAlign.CENTER,
                                size=12,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                    ),
                )
            )
        else:
            for musica in ordenadas:
                async def selecionar_musica(e, musica_selecionada=musica):
                    await on_tocar(musica_selecionada)

                lista_musicas.controls.append(
                    _cartao_musica(musica, selecionar_musica)
                )

        if atualizar_interface:
            lista_musicas.update()

    def alterar_ordenacao(e):
        criterio_atual["valor"] = e.control.value or "nome_az"
        preencher_lista(atualizar_interface=True)

    seletor_ordenacao = ft.Dropdown(
        label="Ordenar por",
        value="nome_az",
        options=OPCOES_ORDENACAO,
        on_select=alterar_ordenacao,
        dense=True,
        expand=True,
        bgcolor=CARD,
        border_color=DESTAQUE,
        focused_border_color=DESTAQUE,
        text_size=13,
    )

    preencher_lista()

    return ft.Column(
        controls=[
            ft.Text(
                "Biblioteca",
                size=23,
                weight=ft.FontWeight.BOLD,
                color=TEXTO,
            ),
            ft.Text(
                "Todas as suas músicas em um só lugar.",
                color=TEXTO_SECUNDARIO,
                size=13,
            ),
            ft.Row(
                controls=[
                    ft.Button(
                        content="Arquivos",
                        icon=ft.Icons.ADD,
                        on_click=on_importar,
                        bgcolor=DESTAQUE,
                        color="#121212",
                        expand=True,
                    ),
                    ft.Button(
                        content="Pasta",
                        icon=ft.Icons.FOLDER_OPEN,
                        on_click=on_importar_pasta,
                        bgcolor=CARD,
                        color=TEXTO,
                        expand=True,
                    ),
                ],
                spacing=10,
            ),
            texto_quantidade,
            seletor_ordenacao,
            lista_musicas,
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


def criar_resultados_busca(musicas, termo, on_tocar):
    """Exibe resultados globais sem alterar a fila de reprodução atual."""
    termo = (termo or "").strip().casefold()

    if not termo:
        return ft.Container(
            padding=20,
            bgcolor=CARD,
            border_radius=14,
            content=ft.Text(
                "Digite o nome de uma música para pesquisar.",
                color=TEXTO_SECUNDARIO,
                text_align=ft.TextAlign.CENTER,
            ),
        )

    encontradas = [
        musica
        for musica in musicas
        if termo in str(musica.get("nome", "")).casefold()
    ]

    if not encontradas:
        return ft.Container(
            padding=20,
            bgcolor=CARD,
            border_radius=14,
            content=ft.Column(
                controls=[
                    ft.Icon(ft.Icons.SEARCH_OFF, color=DESTAQUE, size=32),
                    ft.Text(
                        "Nenhuma música encontrada",
                        weight=ft.FontWeight.BOLD,
                        color=TEXTO,
                    ),
                    ft.Text(
                        "Tente pesquisar usando outro nome.",
                        color=TEXTO_SECUNDARIO,
                        size=12,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
            ),
        )

    controles = [
        ft.Text(
            f"{len(encontradas)} resultado(s)",
            color=DESTAQUE,
            size=12,
            weight=ft.FontWeight.BOLD,
        )
    ]

    for musica in encontradas:
        async def selecionar_musica(e, musica_selecionada=musica):
            await on_tocar(musica_selecionada)

        controles.append(_cartao_musica(musica, selecionar_musica))

    return ft.Column(
        controls=controles,
        spacing=9,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


def _cartao_musica(musica, selecionar_musica):
    return ft.Container(
        bgcolor=CARD,
        border_radius=12,
        padding=12,
        on_click=selecionar_musica,
        content=ft.Row(
            controls=[
                criar_icone_musica(44),
                ft.Column(
                    controls=[
                        ft.Text(
                            musica.get("nome", "Música sem nome"),
                            color=TEXTO,
                            weight=ft.FontWeight.BOLD,
                            size=13,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            "Toque para reproduzir",
                            color=TEXTO_SECUNDARIO,
                            size=11,
                        ),
                    ],
                    spacing=4,
                    expand=True,
                ),
                ft.Icon(ft.Icons.PLAY_ARROW, color=DESTAQUE),
            ],
            spacing=10,
        ),
    )
