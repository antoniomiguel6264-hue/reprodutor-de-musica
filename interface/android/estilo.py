"""Elementos visuais compartilhados do Music Play para Android."""

import flet as ft

FUNDO = "#121212"
BARRA_JANELA = "#1D1B24"
CARD = "#282433"
DESTAQUE = "#A78BFA"
TEXTO = "#FFFFFF"
TEXTO_SECUNDARIO = "#B8B2C7"
BORDA = "#40394D"
ICONE_FUNDO = "#39304D"
ERRO = "#FF7777"

RAIO_CARD = 14
ESPACAMENTO_TELA = 14


def criar_icone_musica(tamanho=44, icone=None):
    """Cria o mesmo bloco de ícone usado nas listas e no player."""
    return ft.Container(
        width=tamanho,
        height=tamanho,
        bgcolor=ICONE_FUNDO,
        border_radius=11,
        alignment=ft.Alignment.CENTER,
        content=ft.Icon(
            icone or ft.Icons.MUSIC_NOTE,
            color=DESTAQUE,
            size=max(20, int(tamanho * 0.52)),
        ),
    )


def criar_cartao(conteudo, padding=14, margem=None):
    """Superfície padrão para agrupar informações e ações."""
    return ft.Container(
        bgcolor=CARD,
        border=ft.Border.all(1, BORDA),
        border_radius=RAIO_CARD,
        padding=padding,
        margin=margem,
        content=conteudo,
    )


def criar_cabecalho(titulo, subtitulo=None, tamanho=23):
    controles = [
        ft.Text(
            titulo,
            size=tamanho,
            weight=ft.FontWeight.BOLD,
            color=TEXTO,
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
    ]
    if subtitulo:
        controles.append(
            ft.Text(subtitulo, color=TEXTO_SECUNDARIO, size=13)
        )
    return ft.Column(controls=controles, spacing=4, tight=True)
