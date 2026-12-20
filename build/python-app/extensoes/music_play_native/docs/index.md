# Introduction

MusicPlayNative for Flet.

## Examples

```
import flet as ft

from music_play_native import MusicPlayNative


def main(page: ft.Page):
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    page.add(

                ft.Container(height=150, width=300, alignment = ft.Alignment.CENTER, bgcolor=ft.Colors.PURPLE_200, content=MusicPlayNative(
                    tooltip="My new MusicPlayNative Control tooltip",
                    value = "My new MusicPlayNative Flet Control",
                ),),

    )


ft.run(main)
```

## Classes

[MusicPlayNative](MusicPlayNative.md)
