from pathlib import Path
import os

import flet as ft

from interface.android.estilo import (
    FUNDO, CARD, DESTAQUE, TEXTO, TEXTO_SECUNDARIO, criar_cartao,
)


def _obter_pasta_musicas():
    pasta_dados = os.environ.get("FLET_APP_STORAGE_DATA")
    if pasta_dados:
        return Path(pasta_dados) / "musicas"

    return (
        Path.home()
        / ".local"
        / "share"
        / "reprodutor-musical"
        / "musicas"
    )


def _calcular_armazenamento(musicas):
    pasta_musicas = _obter_pasta_musicas()
    total_bytes = 0
    arquivos_encontrados = 0

    for musica in musicas:
        caminho = Path(str(musica.get("caminho", "")))
        if not caminho.is_absolute():
            caminho = pasta_musicas.parent / caminho

        try:
            if caminho.is_file():
                total_bytes += caminho.stat().st_size
                arquivos_encontrados += 1
        except OSError:
            continue

    total_mb = total_bytes / (1024 * 1024)
    if total_mb >= 1024:
        tamanho = f"{total_mb / 1024:.2f} GB"
    else:
        tamanho = f"{total_mb:.1f} MB"

    return tamanho, arquivos_encontrados


def _cartao(titulo, icone, conteudo):
    return criar_cartao(
        ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(icone, color=DESTAQUE, size=21),
                        ft.Text(
                            titulo,
                            color=TEXTO,
                            size=16,
                            weight=ft.FontWeight.BOLD,
                        ),
                    ],
                    spacing=10,
                ),
                conteudo,
            ],
            spacing=14,
        ),
        padding=16,
    )


def criar_configuracoes(
    musicas,
    tema_visual,
    modo_aleatorio,
    modo_repeticao,
    on_tema,
    on_aleatorio,
    on_repeticao,
    on_gerenciar_armazenamento,
):
    tamanho, arquivos_encontrados = _calcular_armazenamento(musicas)

    seletor_tema = ft.Dropdown(
        label="Tema visual",
        value=tema_visual,
        options=[
            ft.DropdownOption(key="violeta", text="Noite Violeta"),
            ft.DropdownOption(key="azul", text="Azul Noturno"),
        ],
        border_color=DESTAQUE,
        focused_border_color=DESTAQUE,
        bgcolor=FUNDO,
        on_select=on_tema,
    )

    return ft.Column(
        controls=[
            ft.Text(
                "Configurações",
                size=23,
                weight=ft.FontWeight.BOLD,
                color=TEXTO,
            ),
            ft.Text(
                "Personalize o funcionamento do Music Play.",
                color=TEXTO_SECUNDARIO,
                size=13,
            ),
            _cartao(
                "Informações do aplicativo",
                ft.Icons.INFO_OUTLINE,
                ft.Column(
                    controls=[
                        ft.Text("Music Play", color=TEXTO, weight=ft.FontWeight.BOLD),
                        ft.Text("Versão 1.0.0", color=TEXTO_SECUNDARIO, size=12),
                        ft.Text(
                            "Reprodutor de músicas desenvolvido com Python e Flet.",
                            color=TEXTO_SECUNDARIO,
                            size=12,
                        ),
                    ],
                    spacing=5,
                ),
            ),
            _cartao(
                "Gerenciamento do armazenamento",
                ft.Icons.STORAGE,
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Column(
                                    controls=[
                                        ft.Text("Espaço ocupado", color=TEXTO_SECUNDARIO, size=12),
                                        ft.Text(tamanho, color=TEXTO, size=19, weight=ft.FontWeight.BOLD),
                                    ],
                                    expand=True,
                                    spacing=3,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text("Músicas", color=TEXTO_SECUNDARIO, size=12),
                                        ft.Text(
                                            str(len(musicas)),
                                            color=TEXTO,
                                            size=19,
                                            weight=ft.FontWeight.BOLD,
                                        ),
                                    ],
                                    spacing=3,
                                ),
                            ],
                        ),
                        ft.Text(
                            f"{arquivos_encontrados} arquivo(s) encontrado(s) no armazenamento do aplicativo.",
                            color=TEXTO_SECUNDARIO,
                            size=11,
                        ),
                        ft.Button(
                            "Gerenciar músicas",
                            icon=ft.Icons.LIBRARY_MUSIC,
                            on_click=on_gerenciar_armazenamento,
                        ),
                    ],
                    spacing=10,
                ),
            ),
            _cartao(
                "Opções de reprodução",
                ft.Icons.HEADPHONES,
                ft.Column(
                    controls=[
                        ft.Switch(
                            label="Reprodução aleatória",
                            value=modo_aleatorio,
                            active_color=DESTAQUE,
                            on_change=on_aleatorio,
                        ),
                        ft.Switch(
                            label="Repetir música atual",
                            value=modo_repeticao == "musica",
                            active_color=DESTAQUE,
                            on_change=on_repeticao,
                        ),
                        ft.Text(
                            "A reprodução automática da próxima faixa continua ativa.",
                            color=TEXTO_SECUNDARIO,
                            size=11,
                        ),
                    ],
                    spacing=8,
                ),
            ),
            _cartao(
                "Tema visual",
                ft.Icons.PALETTE_OUTLINED,
                ft.Column(
                    controls=[
                        seletor_tema,
                        ft.Text(
                            "Escolha a cor de destaque do aplicativo. O fundo escuro será mantido.",
                            color=TEXTO_SECUNDARIO,
                            size=11,
                        ),
                    ],
                    spacing=8,
                ),
            ),
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
