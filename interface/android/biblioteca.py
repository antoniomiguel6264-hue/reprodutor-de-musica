import unicodedata

import flet as ft

from interface.android.estilo import (
    FUNDO,
    CARD,
    DESTAQUE,
    TEXTO,
    TEXTO_SECUNDARIO,
)


def _normalizar(texto):
    """Normaliza texto para permitir buscas sem diferença de acentos."""
    texto = str(texto or "").casefold()
    return "".join(
        caractere
        for caractere in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caractere) != "Mn"
    )


def _criar_item_musica(musica, on_tocar):
    """Monta uma linha visual para uma música da biblioteca."""
    nome = musica.get("nome") or "Música sem título"

    return ft.Container(
        bgcolor=CARD,
        border_radius=12,
        padding=ft.Padding(12, 9, 8, 9),
        content=ft.Row(
            controls=[
                ft.Container(
                    width=42,
                    height=42,
                    border_radius=10,
                    bgcolor="#302A3D",
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        ft.Icons.MUSIC_NOTE,
                        color=DESTAQUE,
                        size=22,
                    ),
                ),
                ft.Column(
                    controls=[
                        ft.Text(
                            nome,
                            color=TEXTO,
                            size=14,
                            weight=ft.FontWeight.W_500,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            "Arquivo MP3",
                            color=TEXTO_SECUNDARIO,
                            size=11,
                            max_lines=1,
                        ),
                    ],
                    spacing=3,
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.IconButton(
                    icon=ft.Icons.PLAY_ARROW,
                    icon_color=DESTAQUE,
                    tooltip="Reproduzir música",
                    on_click=lambda e, item=musica: on_tocar(item),
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def _criar_estado_vazio(titulo, descricao, icone=ft.Icons.LIBRARY_MUSIC):
    return ft.Container(
        bgcolor=CARD,
        border_radius=16,
        padding=ft.Padding(22, 28, 22, 28),
        content=ft.Column(
            controls=[
                ft.Icon(icone, color=DESTAQUE, size=42),
                ft.Text(
                    titulo,
                    color=TEXTO,
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    descricao,
                    color=TEXTO_SECUNDARIO,
                    size=12,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            tight=True,
        ),
    )


def criar_biblioteca(on_importar, on_importar_pasta, on_tocar):
    """Cria a tela da biblioteca de músicas para Android e desktop."""
    from models.musica import listar_musicas

    musicas = listar_musicas()

    cabecalho = ft.Row(
        controls=[
            ft.Column(
                controls=[
                    ft.Text(
                        "Biblioteca",
                        color=TEXTO,
                        size=23,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        f"{len(musicas)} música(s) na biblioteca",
                        color=TEXTO_SECUNDARIO,
                        size=12,
                    ),
                ],
                spacing=3,
                expand=True,
            ),
            ft.Icon(
                ft.Icons.LIBRARY_MUSIC,
                color=DESTAQUE,
                size=27,
            ),
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    botoes_importacao = ft.Row(
        controls=[
            ft.TextButton(
                "Arquivos",
                icon=ft.Icons.ADD,
                on_click=on_importar,
            ),
            ft.TextButton(
                "Pasta",
                icon=ft.Icons.FOLDER_OPEN,
                on_click=on_importar_pasta,
            ),
        ],
        spacing=8,
        wrap=True,
    )

    if musicas:
        lista = ft.Column(
            controls=[
                _criar_item_musica(musica, on_tocar)
                for musica in musicas
            ],
            spacing=8,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )
    else:
        lista = _criar_estado_vazio(
            "Sua biblioteca está vazia",
            "Importe arquivos MP3 ou selecione uma pasta para adicionar músicas.",
        )

    return ft.Column(
        controls=[
            cabecalho,
            botoes_importacao,
            lista,
        ],
        spacing=16,
        expand=True,
    )


def criar_resultados_busca(musicas, termo, on_tocar):
    """Cria a lista filtrada usada pela pesquisa global."""
    termo_normalizado = _normalizar(termo)

    if not termo_normalizado:
        return _criar_estado_vazio(
            "Pesquise suas músicas",
            "Digite o nome de uma música para encontrar resultados.",
            ft.Icons.SEARCH,
        )

    resultados = [
        musica
        for musica in musicas
        if termo_normalizado in _normalizar(musica.get("nome", ""))
    ]

    if not resultados:
        return _criar_estado_vazio(
            "Nenhuma música encontrada",
            "Tente pesquisar usando outro nome ou trecho do título.",
            ft.Icons.SEARCH_OFF,
        )

    return ft.Column(
        controls=[
            ft.Text(
                f"{len(resultados)} resultado(s)",
                color=TEXTO_SECUNDARIO,
                size=12,
            ),
            *[
                _criar_item_musica(musica, on_tocar)
                for musica in resultados
            ],
        ],
        spacing=8,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )
