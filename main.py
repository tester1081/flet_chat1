import os
import base64
import mimetypes
import flet as ft
from flet import Colors, Icons

# Helper: return a src string for ft.Image.
# - If assets/<name> exists, return a data:image/...;base64,... URI (guaranteed to load).
# - Otherwise return just the filename (works if Flet serves static assets).
def asset_src(name):
    path = os.path.join("assets", name)
    # Debug log (check Render logs)
    print(f"Looking for asset: {path}  exists={os.path.exists(path)}")
    if os.path.exists(path):
        mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
        with open(path, "rb") as f:
            b = base64.b64encode(f.read()).decode("ascii")
        return f"data:{mime};base64,{b}"
    # fallback: plain filename
    return name

def main(page: ft.Page):
    page.title = "ChatGPT"
    page.bgcolor = Colors.BLACK

    shared_messages = []
    edit_messages = []

    def full_refresh(e):
        page.clean()
        main(page)

    def build_chat_bubbles():
        chats = []
        for m in shared_messages:
            if m["role"] == "User":
                chats.append(
                    ft.Row(
                        controls=[
                            ft.Container(
                                padding=15,
                                margin=10,
                                width=300,
                                border_radius=20,
                                bgcolor=Colors.WHITE24,
                                content=ft.Text(
                                    m["text"],
                                    color=Colors.WHITE,
                                    size=15,
                                ),
                            )
                        ],
                        alignment="end",
                    )
                )
            else:
                # Use asset_src to guarantee load
                img_src = asset_src("IMG_20250905_114423.jpg")
                chats.append(
                    ft.Row(
                        controls=[
                            ft.Container(
                                padding=5,
                                bgcolor=Colors.BLACK,
                                margin=0,
                                border_radius=20,
                                width=300,
                                content=ft.Column(
                                    controls=[
                                        ft.Text(
                                            m["text"],
                                            size=15,
                                            color=Colors.WHITE,
                                        ),
                                        ft.Image(
                                            src=img_src,
                                            width=300,
                                            height=100,
                                        ),
                                    ]
                                ),
                            )
                        ],
                    )
                )
        return chats

    def route_change(e: ft.RouteChangeEvent):
        page.views.clear()

        if page.route == "/":
            menu_icon = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Container(width=28, height=2, bgcolor="white", border_radius=20),
                        ft.Container(width=20, height=2, bgcolor="white", border_radius=20),
                    ]
                )
            )

            header = ft.Row(
                controls=[
                    menu_icon,
                    ft.Text("ChatGPT", size=15, color=Colors.WHITE),
                    ft.Container(expand=1),
                    ft.Image(src=asset_src("pen.png"), width=19, height=19),
                    ft.PopupMenuButton(
                        icon=ft.Icons.MORE_VERT,
                        icon_color=Colors.WHITE,
                        icon_size=19,
                        items=[
                            ft.ElevatedButton("Editor", on_click=lambda e: page.go("/editors")),
                            ft.ElevatedButton("Reset", on_click=full_refresh),
                        ],
                    ),
                ]
            )

            line = ft.Divider(height=4, thickness=1, opacity=0.1)

            home_body = ft.ListView(
                expand=1,
                auto_scroll=True,
                spacing=10,
                controls=build_chat_bubbles()
            )

            div = ft.Divider(color=Colors.WHITE, opacity=0.1, height=1)

            user_inp = ft.TextField(
                border_radius=20,
                bgcolor=Colors.WHITE24,
                multiline=True,
                max_lines=10,
                min_lines=1,
                hint_text="Ask anything...",
                color=Colors.WHITE,
                focused_border_color=Colors.BLACK12,
                cursor_color=Colors.WHITE,
                hint_style=ft.TextStyle(color=Colors.WHITE),
                expand=True,
                suffix=ft.IconButton(
                    icon=Icons.ARROW_UPWARD,
                    icon_color=Colors.BLACK,
                    bgcolor=Colors.WHITE,
                ),
            )

            left_btn = ft.Container(
                width=40,
                height=40,
                bgcolor=Colors.WHITE24,
                border_radius=20,
                alignment=ft.alignment.center,
                content=ft.Image(src=asset_src("image-gallery.png"), width=20, height=20),
                margin=ft.margin.only(right=5),
            )

            cont = ft.Row(controls=[left_btn, user_inp])

            page.views.append(
                ft.View(
                    "/",
                    bgcolor=Colors.BLACK,
                    controls=[header, line, home_body, div, cont],
                )
            )

        elif page.route == "/editors":
            drop_shii = ft.Dropdown(
                expand=1,
                hint_text="Select Chat Row",
                hint_style=ft.TextStyle(color=Colors.WHITE, size=19),
                text_style=ft.TextStyle(color=Colors.WHITE),
                options=[ft.dropdown.Option("User"), ft.dropdown.Option("Chat Gpt")],
            )

            edit_inp = ft.TextField(bgcolor=Colors.WHITE, border_radius=20)

            edit_body = ft.ListView(expand=True, spacing=10)
            for m in edit_messages:
                if m["role"] == "User":
                    edit_body.controls.append(
                        ft.Row(
                            alignment="end",
                            controls=[
                                ft.Container(
                                    content=ft.Text(m["text"], color=Colors.WHITE, size=15),
                                    padding=10,
                                    margin=5,
                                    bgcolor=Colors.BLUE,
                                    border_radius=15,
                                    width=250,
                                )
                            ],
                        )
                    )
                else:
                    edit_body.controls.append(
                        ft.Row(
                            alignment="start",
                            controls=[
                                ft.Container(
                                    content=ft.Text(m["text"], color=Colors.BLACK, size=15),
                                    padding=10,
                                    margin=5,
                                    bgcolor=Colors.WHITE,
                                    border_radius=15,
                                    width=250,
                                )
                            ],
                        )
                    )

            def add_msg(e=None):
                if drop_shii.value and edit_inp.value and edit_inp.value.strip():
                    role = drop_shii.value
                    text = edit_inp.value.strip()

                    edit_messages.append({"role": role, "text": text})

                    if role == "User":
                        msg = ft.Row(
                            alignment="end",
                            controls=[
                                ft.Container(
                                    content=ft.Text(text, color=Colors.WHITE, size=15),
                                    padding=10,
                                    margin=5,
                                    bgcolor=Colors.BLUE,
                                    border_radius=15,
                                    width=250,
                                )
                            ],
                        )
                    else:
                        msg = ft.Row(
                            alignment="start",
                            controls=[
                                ft.Container(
                                    content=ft.Text(text, color=Colors.BLACK, size=15),
                                    padding=10,
                                    margin=5,
                                    bgcolor=Colors.WHITE,
                                    border_radius=15,
                                    width=250,
                                )
                            ],
                        )

                    edit_body.controls.append(msg)
                    edit_inp.value = ""
                    page.update()

            back_btn = ft.IconButton(
                icon=ft.Icons.ARROW_BACK,
                icon_color=Colors.WHITE,
                icon_size=30,
                on_click=lambda e: page.go("/"),
            )

            def send_to_home(e):
                if not edit_messages:
                    page.snack_bar = ft.SnackBar(ft.Text("Editor is empty — nothing to send"))
                    page.snack_bar.open = True
                    page.update()
                    return

                for m in edit_messages:
                    shared_messages.append(m.copy())

                edit_messages.clear()
                edit_body.controls.clear()
                page.go("/")

            send_page = ft.ElevatedButton(text="Send to Chat", on_click=send_to_home, color=Colors.BLACK)

            add_btn = ft.IconButton(
                icon=ft.Icons.ARROW_UPWARD, icon_color=Colors.BLACK, bgcolor=Colors.WHITE, on_click=add_msg
            )

            top_row = ft.Row(
                controls=[back_btn, ft.Container(expand=1), send_page],
                alignment="spaceBetween",
            )

            page.views.append(
                ft.View(
                    "/editors",
                    bgcolor=Colors.BLACK,
                    controls=[
                        ft.Column(
                            expand=True,
                            controls=[
                                top_row,
                                ft.Text("Editors Page", color=Colors.WHITE, size=30),
                                drop_shii,
                                edit_body,
                                ft.Container(expand=True),
                                ft.Row(controls=[edit_inp, add_btn]),
                            ],
                            alignment="center",
                            horizontal_alignment="center",
                        )
                    ],
                )
            )

        page.update()

    def view_pop(e: ft.ViewPopEvent):
        page.views.pop()
        if page.views:
            page.go(page.views[-1].route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    page.go(page.route)

# START APP - keep assets_dir AND the fallback embedding
ft.app(
    target=main,
    view=ft.AppView.WEB_BROWSER,
    assets_dir="assets",
    port=int(__import__("os").environ.get("PORT", 8080))
)
