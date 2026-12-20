import flet as ft

from interface.android.estilo import (
    FUNDO, CARD, DESTAQUE, TEXTO, TEXTO_SECUNDARIO, criar_icone_musica,
)


def criar_player_compacto(
    estado,
    controles_player,
    alternar_reproducao,
    tocar_proxima,
    abrir_player,
):
    musica = estado["musica_atual"]

    titulo = ft.Text(
        musica["nome"] if musica else "Nenhuma música",
        weight=ft.FontWeight.BOLD,
        size=12,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    subtitulo = ft.Text(
        "Tocando agora"
        if estado["tocando"]
        else ("Pausado" if musica else "Selecione uma música"),
        color=TEXTO_SECUNDARIO,
        size=10,
        max_lines=1,
    )
    botao = ft.IconButton(
        icon=ft.Icons.PAUSE if estado["tocando"] else ft.Icons.PLAY_ARROW,
        icon_color=DESTAQUE,
        disabled=musica is None,
        on_click=alternar_reproducao,
        tooltip="Pausar" if estado["tocando"] else "Reproduzir",
    )
    progresso = ft.ProgressBar(
        value=(
            min(estado["posicao_ms"] / estado["duracao_ms"], 1)
            if estado["duracao_ms"] > 0
            else 0
        ),
        color=DESTAQUE,
        bgcolor="#51465F",
    )

    controles_player.update(
        {
            "titulo_compacto": titulo,
            "subtitulo_compacto": subtitulo,
            "botao_compacto": botao,
            "progresso_compacto": progresso,
        }
    )

    return ft.Container(
        bgcolor=CARD,
        border_radius=14,
        margin=ft.Margin(10, 4, 10, 4),
        padding=ft.Padding(10, 6, 8, 6),
        on_click=lambda e: abrir_player(),
        tooltip="Abrir player completo",
        content=ft.Row(
            controls=[
                criar_icone_musica(42),
                ft.Column(
                    controls=[titulo, subtitulo, progresso],
                    spacing=3,
                    expand=True,
                ),
                botao,
                ft.IconButton(
                    icon=ft.Icons.SKIP_NEXT,
                    icon_color=TEXTO_SECUNDARIO,
                    disabled=not bool(estado["musicas"]),
                    on_click=tocar_proxima,
                    tooltip="Próxima música",
                ),
            ],
            spacing=2,
        ),
    )


def criar_player_expandido(
    estado,
    controles_player,
    formatar_tempo,
    alternar_reproducao,
    tocar_anterior,
    tocar_proxima,
    previsualizar_posicao,
    alterar_posicao,
    alterar_volume_player,
    alternar_repeticao,
    alternar_aleatorio,
    adicionar_a_playlist,
    tocar_musica_fila,
    remover_musica_fila,
    limpar_fila,
    fechar_player,
    dimensoes,
):
    largura, altura = dimensoes()
    tamanho_capa = max(150, min(largura - 64, altura * 0.34, 280))
    musica = estado["musica_atual"]
    modo_repeticao = estado.get("modo_repeticao", "nenhum")

    titulo = ft.Text(
        musica["nome"] if musica else "Nenhuma música selecionada",
        size=19 if largura < 400 else 21,
        weight=ft.FontWeight.BOLD,
        text_align=ft.TextAlign.CENTER,
        max_lines=2,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    slider_posicao = ft.Slider(
        min=0,
        max=max(estado["duracao_ms"], 1),
        value=min(
            estado["posicao_ms"],
            max(estado["duracao_ms"], 1),
        ),
        active_color=DESTAQUE,
        inactive_color=CARD,
        disabled=musica is None or estado["duracao_ms"] <= 0,
        on_change=previsualizar_posicao,
        on_change_end=alterar_posicao,
    )
    texto_posicao = ft.Text(
        formatar_tempo(estado["posicao_ms"]),
        size=11,
        color=TEXTO_SECUNDARIO,
    )
    texto_duracao = ft.Text(
        formatar_tempo(estado["duracao_ms"]),
        size=11,
        color=TEXTO_SECUNDARIO,
    )
    subtitulo = ft.Text(
        "Tocando agora"
        if estado["tocando"]
        else ("Pausado" if musica else "Selecione uma música"),
        size=13,
        color=TEXTO_SECUNDARIO,
        text_align=ft.TextAlign.CENTER,
    )
    botao_play = ft.IconButton(
        icon=(
            ft.Icons.PAUSE_CIRCLE_FILLED
            if estado["tocando"]
            else ft.Icons.PLAY_CIRCLE_FILLED
        ),
        icon_color=DESTAQUE,
        icon_size=60,
        disabled=musica is None,
        on_click=alternar_reproducao,
        tooltip="Pausar" if estado["tocando"] else "Reproduzir",
    )
    slider_volume = ft.Slider(
        min=0,
        max=1,
        value=estado["volume"],
        active_color=DESTAQUE,
        inactive_color=CARD,
        expand=True,
        on_change=alterar_volume_player,
    )
    texto_volume = ft.Text(
        f"{round(estado['volume'] * 100)}%",
        size=11,
        color=TEXTO_SECUNDARIO,
        width=34,
        text_align=ft.TextAlign.END,
    )
    botao_aleatorio = ft.IconButton(
        icon=ft.Icons.SHUFFLE,
        icon_color=(
            DESTAQUE
            if estado.get("modo_aleatorio", False)
            else TEXTO_SECUNDARIO
        ),
        icon_size=21,
        disabled=musica is None,
        on_click=alternar_aleatorio,
        tooltip=(
            "Reprodução aleatória: ativada"
            if estado.get("modo_aleatorio", False)
            else "Reprodução aleatória: desativada"
        ),
    )
    botao_repetir = ft.IconButton(
        icon=(
            ft.Icons.REPEAT_ONE
            if modo_repeticao == "musica"
            else ft.Icons.REPEAT
        ),
        icon_color=DESTAQUE if modo_repeticao == "musica" else TEXTO_SECUNDARIO,
        disabled=musica is None,
        on_click=alternar_repeticao,
        tooltip=(
            "Repetir música: ativado"
            if modo_repeticao == "musica"
            else "Repetir música: desativado"
        ),
    )

    controles_fila = ft.Column(spacing=7, tight=True)
    fila_atual = estado.get("fila_reproducao", [])

    if fila_atual:
        for posicao, faixa in enumerate(fila_atual, start=1):
            async def reproduzir_faixa_fila(e, faixa_selecionada=faixa):
                await tocar_musica_fila(faixa_selecionada)

            controles_fila.controls.append(
                ft.Container(
                    bgcolor=CARD,
                    border_radius=10,
                    padding=ft.Padding(9, 6, 5, 6),
                    content=ft.Row(
                        controls=[
                            ft.Text(str(posicao), color=DESTAQUE, size=12, width=20),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        faixa.get("nome", "Música sem nome"),
                                        color=TEXTO,
                                        size=12,
                                        weight=ft.FontWeight.BOLD,
                                        max_lines=1,
                                        overflow=ft.TextOverflow.ELLIPSIS,
                                    ),
                                    ft.Text("Próxima música", color=TEXTO_SECUNDARIO, size=10),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.PLAY_ARROW,
                                icon_color=DESTAQUE,
                                tooltip="Reproduzir agora",
                                on_click=reproduzir_faixa_fila,
                            ),
                            ft.IconButton(
                                icon=ft.Icons.CLOSE,
                                icon_color=TEXTO_SECUNDARIO,
                                tooltip="Remover da fila",
                                on_click=lambda e, m=faixa: remover_musica_fila(m),
                            ),
                        ],
                        spacing=4,
                    ),
                )
            )
    else:
        controles_fila.controls.append(
            ft.Text("Não há próximas músicas na fila.", color=TEXTO_SECUNDARIO, size=12)
        )

    secao_fila = ft.Container(
        bgcolor=FUNDO,
        border=ft.Border.all(1, CARD),
        border_radius=14,
        padding=12,
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.QUEUE_MUSIC, color=DESTAQUE, size=19),
                                ft.Text("Próximas músicas", color=TEXTO, weight=ft.FontWeight.BOLD, size=14),
                                ft.Text(f"({len(fila_atual)})", color=TEXTO_SECUNDARIO, size=12),
                            ],
                            spacing=7,
                        ),
                        ft.TextButton(
                            "Limpar",
                            icon=ft.Icons.DELETE_SWEEP,
                            disabled=not bool(fila_atual),
                            on_click=limpar_fila,
                            style=ft.ButtonStyle(color=DESTAQUE),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                controles_fila,
            ],
            spacing=9,
        ),
    )

    controles_player.update(
        {
            "titulo_expandido": titulo,
            "subtitulo_expandido": subtitulo,
            "slider_posicao": slider_posicao,
            "texto_posicao": texto_posicao,
            "texto_duracao": texto_duracao,
            "botao_expandido": botao_play,
            "botao_repetir": botao_repetir,
            "botao_aleatorio": botao_aleatorio,
            "slider_volume": slider_volume,
            "texto_volume": texto_volume,
            "lista_fila": controles_fila,
        }
    )

    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.KEYBOARD_ARROW_DOWN,
                        icon_color=TEXTO,
                        icon_size=29,
                        on_click=lambda e: fechar_player(),
                        tooltip="Fechar player",
                    ),
                    ft.Text(
                        "REPRODUZINDO AGORA",
                        size=12,
                        weight=ft.FontWeight.BOLD,
                        expand=True,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Container(width=48),
                ],
            ),
            ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER,
                content=ft.Container(
                    width=tamanho_capa,
                    height=tamanho_capa,
                    bgcolor=CARD,
                    border_radius=22,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        ft.Icons.MUSIC_NOTE,
                        size=85 if largura < 400 else 100,
                        color=DESTAQUE,
                    ),
                ),
            ),
            ft.Column(
                controls=[titulo, subtitulo],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=7,
            ),
            ft.Column(
                controls=[
                    slider_posicao,
                    ft.Row(
                        controls=[texto_posicao, texto_duracao],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                ],
                spacing=0,
            ),
            ft.Row(
                controls=[
                    botao_aleatorio,
                    ft.IconButton(
                        icon=ft.Icons.SKIP_PREVIOUS,
                        icon_color=TEXTO,
                        icon_size=23,
                        disabled=not bool(estado["musicas"]),
                        on_click=tocar_anterior,
                        tooltip="Música anterior",
                    ),
                    botao_play,
                    ft.IconButton(
                        icon=ft.Icons.SKIP_NEXT,
                        icon_color=TEXTO,
                        icon_size=23,
                        disabled=not bool(estado["musicas"]),
                        on_click=tocar_proxima,
                        tooltip="Próxima música",
                    ),
                    ft.IconButton(
                        icon=ft.Icons.PLAYLIST_ADD,
                        icon_color=DESTAQUE,
                        icon_size=23,
                        disabled=musica is None,
                        on_click=adicionar_a_playlist,
                        tooltip="Adicionar à playlist",
                    ),
                    botao_repetir,
                ],
                alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                spacing=0,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.Row(
                controls=[
                    ft.Icon(
                        ft.Icons.VOLUME_UP,
                        color=TEXTO_SECUNDARIO,
                        size=20,
                    ),
                    slider_volume,
                    texto_volume,
                ],
                spacing=8,
            ),
            secao_fila,
        ],
        spacing=12,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )
