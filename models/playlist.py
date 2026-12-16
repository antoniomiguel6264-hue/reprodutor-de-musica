
from database.conexao import conectar


# -------------------------
# CRIAR PLAYLIST
# -------------------------

def criar_playlist(nome):

    nome = nome.strip()

    if not nome:
        raise ValueError("Digite um nome para a playlist.")

    conexao = conectar()

    try:

        cursor = conexao.execute("""
            INSERT INTO playlists (nome)
            VALUES (?)
        """, (nome,))

        conexao.commit()

        return cursor.lastrowid

    finally:
        conexao.close()


# -------------------------
# LISTAR PLAYLISTS
# -------------------------

def listar_playlists():

    conexao = conectar()

    try:

        playlists = conexao.execute("""
            SELECT id, nome, data_criacao
            FROM playlists
            ORDER BY id DESC
        """).fetchall()

        return [dict(playlist) for playlist in playlists]

    finally:
        conexao.close()


# -------------------------
# RENOMEAR PLAYLIST
# -------------------------

def renomear_playlist(playlist_id, novo_nome):

    novo_nome = novo_nome.strip()

    if not novo_nome:
        raise ValueError("Digite um novo nome para a playlist.")

    conexao = conectar()

    try:

        playlist = conexao.execute("""
            SELECT id FROM playlists
            WHERE id = ?
        """, (playlist_id,)).fetchone()

        if not playlist:
            raise ValueError("Playlist não encontrada.")

        conexao.execute("""
            UPDATE playlists
            SET nome = ?
            WHERE id = ?
        """, (novo_nome, playlist_id))

        conexao.commit()

    finally:
        conexao.close()


# -------------------------
# ADICIONAR MÚSICA
# -------------------------

def adicionar_musica(playlist_id, musica_id):

    conexao = conectar()

    try:

        playlist = conexao.execute("""
            SELECT id FROM playlists
            WHERE id = ?
        """, (playlist_id,)).fetchone()

        if not playlist:
            raise ValueError("Playlist não encontrada.")

        musica = conexao.execute("""
            SELECT id FROM musicas
            WHERE id = ?
        """, (musica_id,)).fetchone()

        if not musica:
            raise ValueError("Música não encontrada.")

        existente = conexao.execute("""
            SELECT id FROM playlist_musicas
            WHERE playlist_id = ? AND musica_id = ?
        """, (playlist_id, musica_id)).fetchone()

        if existente:
            raise ValueError("Essa música já está na playlist.")

        resultado = conexao.execute("""
            SELECT COALESCE(MAX(posicao), 0) + 1 AS proxima
            FROM playlist_musicas
            WHERE playlist_id = ?
        """, (playlist_id,)).fetchone()

        posicao = resultado["proxima"]

        conexao.execute("""
            INSERT INTO playlist_musicas
            (playlist_id, musica_id, posicao)
            VALUES (?, ?, ?)
        """, (playlist_id, musica_id, posicao))

        conexao.commit()

    finally:
        conexao.close()


# -------------------------
# LISTAR MÚSICAS DA PLAYLIST
# -------------------------

def listar_musicas_playlist(playlist_id):

    conexao = conectar()

    try:

        musicas = conexao.execute("""
            SELECT
                musicas.id,
                musicas.nome,
                musicas.caminho,
                playlist_musicas.posicao

            FROM playlist_musicas

            INNER JOIN musicas
                ON musicas.id = playlist_musicas.musica_id

            WHERE playlist_musicas.playlist_id = ?

            ORDER BY playlist_musicas.posicao
        """, (playlist_id,)).fetchall()

        return [dict(musica) for musica in musicas]

    finally:
        conexao.close()


# -------------------------
# REMOVER MÚSICA DA PLAYLIST
# -------------------------

def remover_musica(playlist_id, musica_id):

    conexao = conectar()

    try:

        conexao.execute("""
            DELETE FROM playlist_musicas
            WHERE playlist_id = ? AND musica_id = ?
        """, (playlist_id, musica_id))

        conexao.commit()

    finally:
        conexao.close()


# -------------------------
# EXCLUIR PLAYLIST
# -------------------------

def excluir_playlist(playlist_id):

    conexao = conectar()

    try:

        playlist = conexao.execute("""
            SELECT id FROM playlists
            WHERE id = ?
        """, (playlist_id,)).fetchone()

        if not playlist:
            raise ValueError("Playlist não encontrada.")

        conexao.execute("""
            DELETE FROM playlist_musicas
            WHERE playlist_id = ?
        """, (playlist_id,))

        conexao.execute("""
            DELETE FROM playlists
            WHERE id = ?
        """, (playlist_id,))

        conexao.commit()

    finally:
        conexao.close()


# -------------------------
# MOVER MÚSICA NA PLAYLIST
# -------------------------

def mover_musica(playlist_id, musica_id, direcao):

    if direcao not in ("cima", "baixo"):
        raise ValueError("Direção inválida.")

    conexao = conectar()

    try:

        conexao.execute("BEGIN")

        musica = conexao.execute("""
            SELECT posicao
            FROM playlist_musicas
            WHERE playlist_id = ? AND musica_id = ?
        """, (playlist_id, musica_id)).fetchone()

        if not musica:
            raise ValueError("Música não encontrada na playlist.")

        posicao_atual = musica["posicao"]

        if direcao == "cima":
            operador = "<"
            ordem = "DESC"
        else:
            operador = ">"
            ordem = "ASC"

        vizinha = conexao.execute(f"""
            SELECT musica_id, posicao
            FROM playlist_musicas
            WHERE playlist_id = ?
            AND posicao {operador} ?
            ORDER BY posicao {ordem}
            LIMIT 1
        """, (playlist_id, posicao_atual)).fetchone()

        if not vizinha:
            conexao.rollback()
            return False

        posicao_vizinha = vizinha["posicao"]
        musica_vizinha = vizinha["musica_id"]

        # Posição temporária para evitar conflito
        conexao.execute("""
            UPDATE playlist_musicas
            SET posicao = -1
            WHERE playlist_id = ? AND musica_id = ?
        """, (playlist_id, musica_id))

        # Mover a música vizinha
        conexao.execute("""
            UPDATE playlist_musicas
            SET posicao = ?
            WHERE playlist_id = ? AND musica_id = ?
        """, (posicao_atual, playlist_id, musica_vizinha))

        # Colocar a música na nova posição
        conexao.execute("""
            UPDATE playlist_musicas
            SET posicao = ?
            WHERE playlist_id = ? AND musica_id = ?
        """, (posicao_vizinha, playlist_id, musica_id))

        conexao.commit()

        return True

    except Exception:

        conexao.rollback()
        raise

    finally:
        conexao.close()
