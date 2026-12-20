import flet as ft


@ft.control("MusicPlayNative")
class MusicPlayNative(ft.Service):
    """Serviço de integração nativa de áudio do Music Play."""

    async def play(
        self,
        path: str,
        title: str,
        artist: str = "",
    ):
        await self._invoke_method(
            "play",
            {
                "path": path,
                "title": title,
                "artist": artist,
            },
        )

    async def pause(self):
        await self._invoke_method("pause")

    async def resume(self):
        await self._invoke_method("resume")

    async def stop(self):
        await self._invoke_method("stop")

    async def seek(self, position_ms: int):
        await self._invoke_method(
            "seek",
            {"position_ms": position_ms},
        )

    async def set_volume(self, volume: float):
        await self._invoke_method(
            "set_volume",
            {"volume": volume},
        )
