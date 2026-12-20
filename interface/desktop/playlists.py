
import flet as ft

from models.playlist import (
    criar_playlist as salvar_playlist,
    listar_playlists,
    adicionar_musica,
    listar_musicas_playlist,
    remover_musica,
    renomear_playlist,
    excluir_playlist,
    mover_musica
)

from models.musica import listar_musicas


def criar_playlists(page, reproduzir_musica=None):

    # =====================================
    # IDENTIDADE VISUAL NOITE VIOLETA
    # =====================================

    FUNDO = "#121212"
    SUPERFICIE = "#282433"
    SUPERFICIE_CLARA = "#332D40"
    DESTAQUE = "#A78BFA"
    TEXTO = "#FFFFFF"
    TEXTO_SECUNDARIO = "#B8B3C7"
    BORDA = "#494354"
    ERRO = "#FF5555"
    SUCESSO = "#A78BFA"

    playlist_atual = None
    playlist_para_renomear = None
    playlist_para_excluir = None

    mensagem = ft.Text(
        "",
        color=TEXTO_SECUNDARIO,
        size=13
    )

    area_conteudo = ft.Column(
        spacing=15,
        expand=True,
        scroll=ft.ScrollMode.AUTO
    )

    # =====================================
    # ATUALIZAR LISTA DE PLAYLISTS
    # =====================================

    def atualizar_lista():

        nonlocal playlist_atual

        playlist_atual = None

        playlists = listar_playlists()

        area_conteudo.controls = [

            ft.Column(
                controls=[
                    ft.Text(
                        "Minhas Playlists",
                        size=30,
                        weight=ft.FontWeight.BOLD,
                        color=TEXTO
                    ),

                    ft.Text(
                        "Organize suas músicas em listas personalizadas.",
                        color=TEXTO_SECUNDARIO,
                        size=14
                    )
                ],
                spacing=5
            ),

            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.ADD,
                            color=FUNDO,
                            size=20
                        ),
                        ft.Text(
                            "Criar Playlist",
                            color=FUNDO,
                            weight=ft.FontWeight.BOLD
                        )
                    ],
                    spacing=8,
                    alignment=ft.MainAxisAlignment.CENTER
                ),
                bgcolor=DESTAQUE,
                padding=12,
                border_radius=10,
                on_click=abrir_dialogo_criar
            ),

            ft.Divider(color=BORDA),

            ft.Row(
                controls=[
                    ft.Icon(
                        ft.Icons.QUEUE_MUSIC,
                        color=DESTAQUE,
                        size=22
                    ),
                    ft.Text(
                        "Suas playlists",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=TEXTO
                    ),
                    ft.Container(
                        content=ft.Text(
                            str(len(playlists)),
                            color=DESTAQUE,
                            size=12,
                            weight=ft.FontWeight.BOLD
                        ),
                        bgcolor=SUPERFICIE_CLARA,
                        padding=8,
                        border_radius=20
                    )
                ],
                spacing=10
            )
        ]

        if not playlists:

            area_conteudo.controls.append(
                ft.Container(
                    bgcolor=SUPERFICIE,
                    border_radius=14,
                    padding=30,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.QUEUE_MUSIC,
                                size=45,
                                color=DESTAQUE
                            ),
                            ft.Text(
                                "Nenhuma playlist criada",
                                size=17,
                                color=TEXTO,
                                weight=ft.FontWeight.BOLD
                            ),
                            ft.Text(
                                "Crie sua primeira playlist para organizar suas músicas.",
                                color=TEXTO_SECUNDARIO,
                                size=13,
                                text_align=ft.TextAlign.CENTER
                            )
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10
                    )
                )
            )

        else:

            for playlist in playlists:

                musicas = listar_musicas_playlist(playlist["id"])

                area_conteudo.controls.append(
                    ft.Container(
                        bgcolor=SUPERFICIE,
                        border=ft.Border.all(1, BORDA),
                        border_radius=14,
                        padding=10,

                        content=ft.Row(
                            controls=[

                                ft.Container(
                                    width=52,
                                    height=52,
                                    bgcolor=SUPERFICIE_CLARA,
                                    border_radius=10,
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Icon(
                                        ft.Icons.QUEUE_MUSIC,
                                        color=DESTAQUE,
                                        size=27
                                    )
                                ),

                                ft.Container(
                                    expand=True,
                                    content=ft.Column(
                                        controls=[
                                            ft.Text(
                                                playlist["nome"],
                                                size=15,
                                                color=TEXTO,
                                                weight=ft.FontWeight.BOLD,
                                                max_lines=1,
                                                overflow=ft.TextOverflow.ELLIPSIS
                                            ),

                                            ft.Text(
                                                f"{len(musicas)} música(s)",
                                                size=12,
                                                color=TEXTO_SECUNDARIO
                                            )
                                        ],
                                        spacing=4
                                    ),
                                    on_click=lambda e, p=playlist:
                                        abrir_playlist(p)
                                ),

                                ft.IconButton(
                                    icon=ft.Icons.EDIT_OUTLINED,
                                    tooltip="Renomear playlist",
                                    icon_color=DESTAQUE,
                                    on_click=lambda e, p=playlist:
                                        abrir_dialogo_renomear(p)
                                ),

                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    tooltip="Excluir playlist",
                                    icon_color=ERRO,
                                    on_click=lambda e, p=playlist:
                                        abrir_dialogo_excluir(p)
                                ),

                                ft.IconButton(
                                    icon=ft.Icons.CHEVRON_RIGHT,
                                    tooltip="Abrir playlist",
                                    icon_color=TEXTO_SECUNDARIO,
                                    on_click=lambda e, p=playlist:
                                        abrir_playlist(p)
                                )

                            ],
                            spacing=5,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER
                        )
                    )
                )

        page.update()

    # =====================================
    # ABRIR PLAYLIST
    # =====================================

    def abrir_playlist(playlist):

        nonlocal playlist_atual

        playlist_atual = playlist

        musicas = listar_musicas_playlist(playlist["id"])

        area_conteudo.controls = [

            ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.ARROW_BACK,
                        tooltip="Voltar",
                        icon_color=DESTAQUE,
                        on_click=lambda e: atualizar_lista()
                    ),

                    ft.Container(
                        expand=True,
                        content=ft.Text(
                            playlist["nome"],
                            size=25,
                            weight=ft.FontWeight.BOLD,
                            color=TEXTO,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS
                        )
                    ),

                    ft.IconButton(
                        icon=ft.Icons.EDIT_OUTLINED,
                        tooltip="Renomear playlist",
                        icon_color=DESTAQUE,
                        on_click=lambda e: abrir_dialogo_renomear(playlist)
                    ),

                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        tooltip="Excluir playlist",
                        icon_color=ERRO,
                        on_click=lambda e: abrir_dialogo_excluir(playlist)
                    )
                ],
                spacing=5
            ),

            ft.Container(
                bgcolor=SUPERFICIE,
                border_radius=12,
                padding=15,
                content=ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.MUSIC_NOTE,
                            color=DESTAQUE,
                            size=25
                        ),
                        ft.Column(
                            controls=[
                                ft.Text(
                                    f"{len(musicas)} música(s)",
                                    color=TEXTO,
                                    weight=ft.FontWeight.BOLD,
                                    size=15
                                ),
                                ft.Text(
                                    "Sua coleção personalizada",
                                    color=TEXTO_SECUNDARIO,
                                    size=12
                                )
                            ],
                            spacing=3
                        )
                    ],
                    spacing=12
                )
            ),

            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.ADD,
                            color=FUNDO
                        ),
                        ft.Text(
                            "Adicionar músicas",
                            color=FUNDO,
                            weight=ft.FontWeight.BOLD
                        )
                    ],
                    spacing=8,
                    alignment=ft.MainAxisAlignment.CENTER
                ),
                bgcolor=DESTAQUE,
                padding=12,
                border_radius=10,
                on_click=abrir_dialogo_adicionar
            ),

            ft.Divider(color=BORDA),

            ft.Text(
                "Músicas da playlist",
                size=19,
                weight=ft.FontWeight.BOLD,
                color=TEXTO
            )
        ]

        if not musicas:

            area_conteudo.controls.append(
                ft.Container(
                    bgcolor=SUPERFICIE,
                    border_radius=12,
                    padding=25,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.MUSIC_OFF,
                                color=DESTAQUE,
                                size=40
                            ),
                            ft.Text(
                                "Playlist vazia",
                                color=TEXTO,
                                size=16,
                                weight=ft.FontWeight.BOLD
                            ),
                            ft.Text(
                                "Adicione músicas da sua biblioteca.",
                                color=TEXTO_SECUNDARIO,
                                size=13
                            )
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8
                    )
                )
            )

        else:

            for indice, musica in enumerate(musicas):

                area_conteudo.controls.append(
                    ft.Container(
                        bgcolor=SUPERFICIE,
                        border=ft.Border.all(1, BORDA),
                        border_radius=12,
                        padding=8,

                        content=ft.Row(
                            controls=[

                                ft.Container(
                                    width=38,
                                    height=38,
                                    bgcolor=SUPERFICIE_CLARA,
                                    border_radius=8,
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Text(
                                        str(indice + 1),
                                        color=DESTAQUE,
                                        weight=ft.FontWeight.BOLD,
                                        size=14
                                    )
                                ),

                                ft.Container(
                                    expand=True,
                                    content=ft.Column(
                                        controls=[
                                            ft.Text(
                                                musica["nome"],
                                                size=14,
                                                color=TEXTO,
                                                weight=ft.FontWeight.BOLD,
                                                max_lines=1,
                                                overflow=ft.TextOverflow.ELLIPSIS
                                            ),

                                            ft.Text(
                                                "Clique para reproduzir",
                                                size=11,
                                                color=TEXTO_SECUNDARIO
                                            )
                                        ],
                                        spacing=3
                                    ),
                                    on_click=lambda e, m=musica, p=playlist:
                                        tocar_musica(p, m)
                                ),

                                ft.IconButton(
                                    icon=ft.Icons.ARROW_UPWARD,
                                    tooltip="Mover para cima",
                                    icon_color=DESTAQUE,
                                    disabled=(indice == 0),
                                    on_click=lambda e, m=musica:
                                        alterar_ordem(m, "cima")
                                ),

                                ft.IconButton(
                                    icon=ft.Icons.ARROW_DOWNWARD,
                                    tooltip="Mover para baixo",
                                    icon_color=DESTAQUE,
                                    disabled=(indice == len(musicas) - 1),
                                    on_click=lambda e, m=musica:
                                        alterar_ordem(m, "baixo")
                                ),

                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    tooltip="Remover da playlist",
                                    icon_color=ERRO,
                                    on_click=lambda e, m=musica:
                                        excluir_musica(m)
                                )

                            ],
                            spacing=4,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER
                        )
                    )
                )

        page.update()

    # =====================================
    # ALTERAR ORDEM DAS MÚSICAS
    # =====================================

    def alterar_ordem(musica, direcao):

        if playlist_atual is None:
            return

        try:

            resultado = mover_musica(
                playlist_atual["id"],
                musica["id"],
                direcao
            )

            if resultado:
                mensagem.value = "Ordem das músicas atualizada."
                mensagem.color = SUCESSO
            else:
                mensagem.value = "A música já está nessa extremidade."
                mensagem.color = TEXTO_SECUNDARIO

            abrir_playlist(playlist_atual)

        except Exception as erro:

            mensagem.value = str(erro)
            mensagem.color = ERRO

            page.update()

    # =====================================
    # REPRODUZIR MÚSICA
    # =====================================

    def tocar_musica(playlist, musica):

        if reproduzir_musica is None:

            mensagem.value = (
                "A reprodução pela playlist ainda não foi conectada."
            )

            page.update()
            return

        reproduzir_musica(
            playlist["id"],
            musica["id"]
        )

    # =====================================
    # REMOVER MÚSICA
    # =====================================

    def excluir_musica(musica):

        if playlist_atual is None:
            return

        try:

            remover_musica(
                playlist_atual["id"],
                musica["id"]
            )

            mensagem.value = "Música removida da playlist."
            mensagem.color = SUCESSO

            abrir_playlist(playlist_atual)

        except Exception as erro:

            mensagem.value = str(erro)
            mensagem.color = ERRO

            page.update()

    # =====================================
    # CRIAR PLAYLIST
    # =====================================

    campo_nome = ft.TextField(
        label="Nome da playlist",
        hint_text="Ex: Minhas músicas favoritas",
        autofocus=True,
        width=350,
        bgcolor=SUPERFICIE,
        color=TEXTO,
        focused_border_color=DESTAQUE,
        border_color=BORDA,
        cursor_color=DESTAQUE
    )

    def fechar_dialogo_criar(e):

        dialogo_criar.open = False
        page.update()

    def salvar(e):

        nome = (campo_nome.value or "").strip()

        if not nome:

            mensagem.value = "Digite um nome para a playlist."
            mensagem.color = ERRO

            page.update()
            return

        try:

            salvar_playlist(nome)

            dialogo_criar.open = False
            campo_nome.value = ""

            mensagem.value = "Playlist criada com sucesso!"
            mensagem.color = SUCESSO

            atualizar_lista()

        except Exception as erro:

            mensagem.value = str(erro)
            mensagem.color = ERRO

            page.update()

    dialogo_criar = ft.AlertDialog(
        modal=True,
        bgcolor=SUPERFICIE,
        title=ft.Text("Criar playlist", color=TEXTO),
        content=campo_nome,
        actions=[
            ft.TextButton(
                "Cancelar",
                style=ft.ButtonStyle(color=TEXTO_SECUNDARIO),
                on_click=fechar_dialogo_criar
            ),
            ft.TextButton(
                "Criar",
                style=ft.ButtonStyle(color=DESTAQUE),
                on_click=salvar
            )
        ]
    )

    page.overlay.append(dialogo_criar)

    def abrir_dialogo_criar(e):

        campo_nome.value = ""
        dialogo_criar.open = True

        page.update()

    # =====================================
    # RENOMEAR PLAYLIST
    # =====================================

    campo_novo_nome = ft.TextField(
        label="Novo nome",
        hint_text="Digite o novo nome",
        autofocus=True,
        width=350,
        bgcolor=SUPERFICIE,
        color=TEXTO,
        focused_border_color=DESTAQUE,
        border_color=BORDA,
        cursor_color=DESTAQUE
    )

    def fechar_dialogo_renomear(e):

        dialogo_renomear.open = False
        page.update()

    def salvar_novo_nome(e):

        nonlocal playlist_para_renomear

        novo_nome = (campo_novo_nome.value or "").strip()

        if not novo_nome:

            mensagem.value = "Digite um novo nome."
            mensagem.color = ERRO

            page.update()
            return

        try:

            renomear_playlist(
                playlist_para_renomear["id"],
                novo_nome
            )

            playlist_atualizada = {
                **playlist_para_renomear,
                "nome": novo_nome
            }

            dialogo_renomear.open = False

            mensagem.value = "Playlist renomeada com sucesso!"
            mensagem.color = SUCESSO

            if (
                playlist_atual is not None
                and playlist_atual["id"] == playlist_atualizada["id"]
            ):

                abrir_playlist(playlist_atualizada)

            else:

                atualizar_lista()

        except Exception as erro:

            mensagem.value = str(erro)
            mensagem.color = ERRO

            page.update()

    dialogo_renomear = ft.AlertDialog(
        modal=True,
        bgcolor=SUPERFICIE,
        title=ft.Text("Renomear playlist", color=TEXTO),
        content=campo_novo_nome,
        actions=[
            ft.TextButton(
                "Cancelar",
                style=ft.ButtonStyle(color=TEXTO_SECUNDARIO),
                on_click=fechar_dialogo_renomear
            ),
            ft.TextButton(
                "Salvar",
                style=ft.ButtonStyle(color=DESTAQUE),
                on_click=salvar_novo_nome
            )
        ]
    )

    page.overlay.append(dialogo_renomear)

    def abrir_dialogo_renomear(playlist):

        nonlocal playlist_para_renomear

        playlist_para_renomear = playlist

        campo_novo_nome.value = playlist["nome"]

        dialogo_renomear.open = True

        page.update()

    # =====================================
    # EXCLUIR PLAYLIST
    # =====================================

    def fechar_dialogo_excluir(e):

        dialogo_excluir.open = False
        page.update()

    def confirmar_exclusao(e):

        nonlocal playlist_para_excluir

        if playlist_para_excluir is None:
            return

        try:

            excluir_playlist(playlist_para_excluir["id"])

            dialogo_excluir.open = False

            mensagem.value = (
                f"Playlist '{playlist_para_excluir['nome']}' "
                "excluída com sucesso."
            )

            mensagem.color = SUCESSO

            playlist_para_excluir = None

            atualizar_lista()

        except Exception as erro:

            mensagem.value = str(erro)
            mensagem.color = ERRO

            page.update()

    dialogo_excluir = ft.AlertDialog(
        modal=True,
        bgcolor=SUPERFICIE,

        title=ft.Text(
            "Excluir playlist",
            color=TEXTO
        ),

        content=ft.Text(
            "Tem certeza de que deseja excluir esta playlist? "
            "As músicas continuarão na sua biblioteca.",
            color=TEXTO_SECUNDARIO
        ),

        actions=[
            ft.TextButton(
                "Cancelar",
                style=ft.ButtonStyle(color=TEXTO_SECUNDARIO),
                on_click=fechar_dialogo_excluir
            ),
            ft.TextButton(
                "Excluir",
                style=ft.ButtonStyle(color=ERRO),
                on_click=confirmar_exclusao
            )
        ]
    )

    page.overlay.append(dialogo_excluir)

    def abrir_dialogo_excluir(playlist):

        nonlocal playlist_para_excluir

        playlist_para_excluir = playlist

        dialogo_excluir.open = True

        page.update()

    # =====================================
    # ADICIONAR MÚSICAS
    # =====================================

    selecoes = []

    lista_selecao = ft.Column(
        spacing=5,
        scroll=ft.ScrollMode.AUTO,
        height=350
    )

    def fechar_dialogo_adicionar(e):

        dialogo_adicionar.open = False
        page.update()

    def confirmar_adicao(e):

        if playlist_atual is None:
            return

        selecionadas = [
            musica
            for checkbox, musica in selecoes
            if checkbox.value
        ]

        if not selecionadas:

            mensagem.value = "Selecione pelo menos uma música."
            mensagem.color = ERRO

            page.update()
            return

        adicionadas = 0
        ignoradas = 0

        for musica in selecionadas:

            try:

                adicionar_musica(
                    playlist_atual["id"],
                    musica["id"]
                )

                adicionadas += 1

            except ValueError:

                ignoradas += 1

            except Exception as erro:

                mensagem.value = str(erro)
                mensagem.color = ERRO

                page.update()
                return

        dialogo_adicionar.open = False

        mensagem.value = (
            f"{adicionadas} música(s) adicionada(s). "
            f"{ignoradas} já estavam na playlist."
        )

        mensagem.color = SUCESSO

        abrir_playlist(playlist_atual)

    dialogo_adicionar = ft.AlertDialog(
        modal=True,
        bgcolor=SUPERFICIE,
        title=ft.Text("Adicionar músicas", color=TEXTO),

        content=ft.Container(
            width=450,
            content=lista_selecao
        ),

        actions=[
            ft.TextButton(
                "Cancelar",
                style=ft.ButtonStyle(color=TEXTO_SECUNDARIO),
                on_click=fechar_dialogo_adicionar
            ),
            ft.TextButton(
                "Adicionar selecionadas",
                style=ft.ButtonStyle(color=DESTAQUE),
                on_click=confirmar_adicao
            )
        ]
    )

    page.overlay.append(dialogo_adicionar)

    def abrir_dialogo_adicionar(e):

        selecoes.clear()
        lista_selecao.controls.clear()

        musicas = listar_musicas()

        if not musicas:

            lista_selecao.controls.append(
                ft.Text(
                    "Nenhuma música encontrada na biblioteca.",
                    color=TEXTO_SECUNDARIO
                )
            )

        else:

            for musica in musicas:

                checkbox = ft.Checkbox(
                    label=musica["nome"],
                    value=False,
                    active_color=DESTAQUE,
                    check_color=FUNDO
                )

                selecoes.append((checkbox, musica))

                lista_selecao.controls.append(
                    ft.Container(
                        bgcolor=SUPERFICIE_CLARA,
                        border_radius=8,
                        padding=5,
                        content=checkbox
                    )
                )

        dialogo_adicionar.open = True

        page.update()

    # =====================================
    # INICIALIZAÇÃO
    # =====================================

    atualizar_lista()

    return ft.Container(
        expand=True,
        padding=30,
        bgcolor=FUNDO,

        content=ft.Column(
            controls=[
                mensagem,
                area_conteudo
            ],
            spacing=15,
            expand=True
        )
    )
