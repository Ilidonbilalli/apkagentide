import flet as ft
import json
import urllib.request
import urllib.parse
import os

# A simple beautiful AI Chat App for Android
def main(page: ft.Page):
    page.title = "Antigravity Mobile"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0E1117"
    page.window_width = 400
    page.window_height = 800
    page.padding = 20

    chat_messages = ft.ListView(expand=True, spacing=10, auto_scroll=True)
    user_input = ft.TextField(
        hint_text="Ask Antigravity...",
        expand=True,
        border_radius=20,
        filled=True,
        bgcolor="#1E232B",
        border_color="transparent",
        on_submit=lambda e: send_message(e)
    )

    api_key_input = ft.TextField(
        label="OpenRouter API Key",
        password=True,
        can_reveal_password=True,
        border_radius=10,
        value=page.client_storage.get("api_key") or ""
    )

    def save_settings(e):
        page.client_storage.set("api_key", api_key_input.value)
        settings_dialog.open = False
        page.update()
        page.show_snack_bar(ft.SnackBar(ft.Text("Settings saved!")))

    settings_dialog = ft.AlertDialog(
        title=ft.Text("Settings"),
        content=ft.Column([
            ft.Text("Enter your OpenRouter API Key to start chatting."),
            api_key_input
        ], tight=True),
        actions=[
            ft.TextButton("Save", on_click=save_settings)
        ]
    )
    page.dialog = settings_dialog

    def open_settings(e):
        settings_dialog.open = True
        page.update()

    def send_message(e):
        api_key = page.client_storage.get("api_key")
        if not api_key:
            open_settings(None)
            return

        if not user_input.value:
            return
        
        msg = user_input.value
        user_input.value = ""
        page.update()

        # Add user message
        chat_messages.controls.append(
            ft.Row([
                ft.Container(
                    content=ft.Text(msg, color="white"),
                    bgcolor="#2563EB",
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=15, top_right=15, bottom_left=15),
                )
            ], alignment=ft.MainAxisAlignment.END)
        )
        
        # Thinking bubble
        thinking = ft.Container(
            content=ft.ProgressRing(width=16, height=16, stroke_width=2),
            padding=10
        )
        chat_messages.controls.append(thinking)
        page.update()

        try:
            url = "https://openrouter.ai/api/v1/chat/completions"
            data = {
                "model": "google/gemma-2-9b-it:free",
                "messages": [{"role": "user", "content": msg}]
            }
            req = urllib.request.Request(url, json.dumps(data).encode('utf-8'))
            req.add_header('Content-Type', 'application/json')
            req.add_header('Authorization', f'Bearer {api_key}')

            response = urllib.request.urlopen(req)
            res_data = json.loads(response.read().decode('utf-8'))
            ai_text = res_data['choices'][0]['message']['content']

            chat_messages.controls.remove(thinking)
            chat_messages.controls.append(
                ft.Container(
                    content=ft.Markdown(ai_text, selectable=True, extension_set=ft.MarkdownExtensionSet.GITHUB_FLAVORED),
                    bgcolor="#1A1D24",
                    padding=15,
                    border_radius=ft.border_radius.only(top_left=15, top_right=15, bottom_right=15),
                    width=320
                )
            )
        except Exception as ex:
            chat_messages.controls.remove(thinking)
            chat_messages.controls.append(ft.Text(f"Error: {ex}", color="red"))

        page.update()

    send_btn = ft.IconButton(
        icon=ft.icons.SEND_ROUNDED,
        icon_color="#2563EB",
        on_click=send_message
    )

    page.add(
        ft.AppBar(
            title=ft.Text("Antigravity AI", weight="bold"),
            bgcolor="#0E1117",
            actions=[
                ft.IconButton(ft.icons.SETTINGS, on_click=open_settings)
            ]
        ),
        chat_messages,
        ft.Container(
            content=ft.Row([user_input, send_btn]),
            padding=ft.padding.only(bottom=10)
        )
    )

ft.app(target=main)
