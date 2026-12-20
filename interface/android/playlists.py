import flet as ft

from interface.android.estilo import (
    CARD, DESTAQUE, TEXTO, TEXTO_SECUNDARIO, ERRO, criar_icone_musica,
)
from models.musica import listar_musicas
from models.playlist import (
    adicionar_musica,
    criar_playlist as salvar_playlist,
    excluir_playlist,
    listar_musicas_playlist,
    listar_playlists,
    mover_musica,
    remover_musica,
    renomear_playlist,
)

def criar_playlists(page: ft.Page, on_tocar, on_reordenar=None):
    """Monta a tela Android de playlists e suas ações."""

    playlist_atual = {"dados": None}
    mensagem = ft.Text("", color=TEXTO_SECUNDARIO, size=12)
    area = ft.Column(spacing=14, expand=True, scroll=ft.ScrollMode.AUTO)

    campo_nome = ft.TextField(
        label="Nome da playlist",
        hint_text="Ex.: Minhas favoritas",
        autofocus=True,
        border_radius=10,
    )

    def mostrar_mensagem(texto, sucesso=True):
        mensagem.value = texto
        mensagem.color = DESTAQUE if sucesso else ERRO

    def fechar_dialogo(dialogo):
        dialogo.open = False
        page.update()

    def atualizar_lista():
        playlist_atual["dados"] = None
        playlists = listar_playlists()
        area.controls = [
            ft.Text("Playlists", size=23, weight=ft.FontWeight.BOLD, color=TEXTO),
            ft.Text("Organize suas músicas favoritas.", color=TEXTO_SECUNDARIO, size=13),
            ft.Button(
                content="Criar playlist",
                icon=ft.Icons.ADD,
                on_click=abrir_dialogo_criar,
                bgcolor=DESTAQUE,
                color="#121212",
            ),
            mensagem,
        ]

        if not playlists:
            area.controls.append(
                ft.Container(
                    bgcolor=CARD,
                    border_radius=16,
                    padding=22,
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.Icons.QUEUE_MUSIC, color=DESTAQUE, size=42),
                            ft.Text("Nenhuma playlist criada", weight=ft.FontWeight.BOLD),
                            ft.Text("Toque em 'Criar playlist' para começar.", color=TEXTO_SECUNDARIO, size=12),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                    ),
                )
            )
        else:
            for playlist in playlists:
                quantidade = len(listar_musicas_playlist(playlist["id"]))
                area.controls.append(
                    ft.Container(
                        bgcolor=CARD,
                        border_radius=13,
                        padding=12,
                        content=ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.QUEUE_MUSIC, color=DESTAQUE, size=28),
                                ft.Column(
                                    controls=[
                                        ft.Text(playlist["nome"], weight=ft.FontWeight.BOLD, color=TEXTO, max_lines=1),
                                        ft.Text(f"{quantidade} música(s)", color=TEXTO_SECUNDARIO, size=11),
                                    ],
                                    spacing=3,
                                    expand=True,
                                ),
                                ft.Icon(ft.Icons.CHEVRON_RIGHT, color=TEXTO_SECUNDARIO),
                            ],
                        ),
                        on_click=lambda e, p=playlist: abrir_playlist(p),
                    )
                )
        page.update()

    def salvar_nova_playlist(e):
        nome = (campo_nome.value or "").strip()
        try:
            salvar_playlist(nome)
            fechar_dialogo(dialogo_criar)
            campo_nome.value = ""
            mostrar_mensagem("Playlist criada com sucesso!")
            atualizar_lista()
        except Exception as erro:
            mostrar_mensagem(str(erro), False)
            page.update()

    dialogo_criar = ft.AlertDialog(
        modal=True,
        title=ft.Text("Criar playlist"),
        content=campo_nome,
        actions=[
            ft.TextButton("Cancelar", on_click=lambda e: fechar_dialogo(dialogo_criar)),
            ft.TextButton("Criar", on_click=salvar_nova_playlist),
        ],
    )
    page.overlay.append(dialogo_criar)

    def abrir_dialogo_criar(e=None):
        campo_nome.value = ""
        dialogo_criar.open = True
        page.update()

    campo_novo_nome = ft.TextField(label="Novo nome", border_radius=10)

    def salvar_renomeacao(e):
        playlist = playlist_atual["dados"]
        if not playlist:
            return
        try:
            renomear_playlist(playlist["id"], campo_novo_nome.value or "")
            playlist["nome"] = campo_novo_nome.value.strip()
            fechar_dialogo(dialogo_renomear)
            mostrar_mensagem("Playlist renomeada.")
            abrir_playlist(playlist)
        except Exception as erro:
            mostrar_mensagem(str(erro), False)
            page.update()

    dialogo_renomear = ft.AlertDialog(
        modal=True,
        title=ft.Text("Renomear playlist"),
        content=campo_novo_nome,
        actions=[
            ft.TextButton("Cancelar", on_click=lambda e: fechar_dialogo(dialogo_renomear)),
            ft.TextButton("Salvar", on_click=salvar_renomeacao),
        ],
    )
    page.overlay.append(dialogo_renomear)

    def abrir_renomeacao(e=None):
        playlist = playlist_atual["dados"]
        if not playlist:
            return
        campo_novo_nome.value = playlist["nome"]
        dialogo_renomear.open = True
        page.update()

    def confirmar_exclusao(e):
        playlist = playlist_atual["dados"]
        if not playlist:
            return
        try:
            excluir_playlist(playlist["id"])
            fechar_dialogo(dialogo_excluir)
            mostrar_mensagem("Playlist excluída.")
            atualizar_lista()
        except Exception as erro:
            mostrar_mensagem(str(erro), False)
            page.update()

    dialogo_excluir = ft.AlertDialog(
        modal=True,
        title=ft.Text("Excluir playlist?"),
        content=ft.Text("A playlist e sua organização serão removidas. As músicas continuarão na biblioteca."),
        actions=[
            ft.TextButton("Cancelar", on_click=lambda e: fechar_dialogo(dialogo_excluir)),
            ft.TextButton("Excluir", on_click=confirmar_exclusao),
        ],
    )
    page.overlay.append(dialogo_excluir)

    selecoes = []
    lista_selecao = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, height=330)

    def confirmar_adicao(e):
        playlist = playlist_atual["dados"]
        if not playlist:
            return
        selecionadas = [musica for checkbox, musica in selecoes if checkbox.value]
        if not selecionadas:
            mostrar_mensagem("Selecione pelo menos uma música.", False)
            page.update()
            return

        adicionadas = 0
        ignoradas = 0
        for musica in selecionadas:
            try:
                adicionar_musica(playlist["id"], musica["id"])
                adicionadas += 1
            except ValueError:
                ignoradas += 1
            except Exception as erro:
                mostrar_mensagem(str(erro), False)
                page.update()
                return

        fechar_dialogo(dialogo_adicionar)
        mostrar_mensagem(f"{adicionadas} adicionada(s); {ignoradas} já estavam na playlist.")
        abrir_playlist(playlist)

    dialogo_adicionar = ft.AlertDialog(
        modal=True,
        title=ft.Text("Adicionar músicas"),
        content=ft.Container(width=360, content=lista_selecao),
        actions=[
            ft.TextButton("Cancelar", on_click=lambda e: fechar_dialogo(dialogo_adicionar)),
            ft.TextButton("Adicionar", on_click=confirmar_adicao),
        ],
    )
    page.overlay.append(dialogo_adicionar)

    def abrir_dialogo_adicionar(e=None):
        selecoes.clear()
        lista_selecao.controls.clear()
        musicas = listar_musicas()
        musicas_na_playlist = {m["id"] for m in listar_musicas_playlist(playlist_atual["dados"]["id"])}
        disponiveis = [m for m in musicas if m["id"] not in musicas_na_playlist]

        if not disponiveis:
            lista_selecao.controls.append(ft.Text("Todas as músicas da biblioteca já estão nesta playlist.", color=TEXTO_SECUNDARIO))
        else:
            for musica in disponiveis:
                checkbox = ft.Checkbox(label=musica["nome"], value=False)
                selecoes.append((checkbox, musica))
                lista_selecao.controls.append(checkbox)

        dialogo_adicionar.open = True
        page.update()

    def abrir_playlist(playlist):
        playlist_atual["dados"] = playlist
        musicas = listar_musicas_playlist(playlist["id"])
        area.controls = [
            ft.Row(
                controls=[
                    ft.IconButton(icon=ft.Icons.ARROW_BACK, tooltip="Voltar", on_click=lambda e: atualizar_lista()),
                    ft.Text(playlist["nome"], size=21, weight=ft.FontWeight.BOLD, expand=True, max_lines=1),
                    ft.IconButton(icon=ft.Icons.EDIT, tooltip="Renomear", on_click=abrir_renomeacao),
                    ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, tooltip="Excluir", on_click=lambda e: abrir_dialogo_excluir()),
                ],
                spacing=2,
            ),
            ft.Text(f"{len(musicas)} música(s) nesta playlist.", color=TEXTO_SECUNDARIO, size=12),
            ft.Text("Segure o ícone de arrastar para mudar a ordem.", color=TEXTO_SECUNDARIO, size=11),
            ft.Button(content="Adicionar músicas", icon=ft.Icons.ADD, on_click=abrir_dialogo_adicionar, bgcolor=DESTAQUE, color="#121212"),
            mensagem,
        ]

        if not musicas:
            area.controls.append(ft.Text("Esta playlist ainda está vazia.", color=TEXTO_SECUNDARIO))
        else:
            controles_musicas = []
            for indice, musica in enumerate(musicas):
                controles_musicas.append(
                    ft.Container(
                        key=str(musica["id"]),
                        bgcolor=CARD,
                        border_radius=12,
                        padding=9,
                        content=ft.Row(
                            controls=[
                                ft.ReorderableDragHandle(
                                    content=ft.Icon(ft.Icons.DRAG_INDICATOR, color=TEXTO_SECUNDARIO),
                                    mouse_cursor=ft.MouseCursor.GRAB,
                                ),
                                criar_icone_musica(38),
                                ft.Column(
                                    controls=[
                                        ft.Text(musica["nome"], weight=ft.FontWeight.BOLD, max_lines=1, color=TEXTO),
                                        ft.Text(f"Faixa {indice + 1}", color=TEXTO_SECUNDARIO, size=10),
                                    ],
                                    spacing=2,
                                    expand=True,
                                ),
                                ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, tooltip="Remover da playlist", on_click=lambda e, m=musica: remover_faixa(m)),
                            ],
                            spacing=0,
                        ),
                        on_click=lambda e, m=musica, p=playlist: tocar_faixa(p, m),
                    )
                )

            area.controls.append(
                ft.ReorderableListView(
                    controls=controles_musicas,
                    show_default_drag_handles=False,
                    on_reorder=lambda e, p=playlist: reordenar_faixa(e, p),
                    height=max(240, (page.height or 800) * 0.55),
                )
            )
        page.update()

    def abrir_dialogo_excluir():
        dialogo_excluir.open = True
        page.update()

    def reordenar_faixa(evento, playlist):
        """Persiste a nova posição e atualiza a fila de reprodução, se necessário."""
        try:
            indice_antigo = int(evento.old_index)
            indice_novo = int(evento.new_index)

            diferenca = indice_novo - indice_antigo
            if diferenca == 0:
                return

            musica = listar_musicas_playlist(playlist["id"])[indice_antigo]
            direcao = "baixo" if diferenca > 0 else "cima"
            for _ in range(abs(diferenca)):
                mover_musica(playlist["id"], musica["id"], direcao)

            nova_fila = listar_musicas_playlist(playlist["id"])
            if on_reordenar:
                on_reordenar(playlist["id"], nova_fila)

            mostrar_mensagem("Ordem da playlist atualizada.")
            abrir_playlist(playlist)
        except Exception as erro:
            mostrar_mensagem(f"Não foi possível reordenar: {erro}", False)
            abrir_playlist(playlist)

    def remover_faixa(musica):
        playlist = playlist_atual["dados"]
        if not playlist:
            return
        try:
            remover_musica(playlist["id"], musica["id"])
            mostrar_mensagem("Música removida da playlist.")
            abrir_playlist(playlist)
        except Exception as erro:
            mostrar_mensagem(str(erro), False)
            page.update()

    async def tocar_faixa(playlist, musica):
        if on_tocar is None:
            mostrar_mensagem("A reprodução pela playlist ainda não foi conectada.", False)
            page.update()
            return
        await on_tocar(playlist["id"], musica["id"])

    atualizar_lista()
    return ft.Column(controls=[area], expand=True, spacing=0)
