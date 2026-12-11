"""Кнопка бокового меню."""

import customtkinter as ctk

from app import theme


class NavButton(ctk.CTkButton):
    """Кнопка, которая открывает страницу page_key при нажатии."""

    def __init__(self, master, text, icon, page_key, on_select):
        super().__init__(
            master,
            text="  " + icon + "   " + text,
            anchor="w",
            height=32,
            corner_radius=8,
            fg_color="transparent",
            hover_color=theme.NAV_HOVER,
            text_color=theme.TEXT,
            font=theme.make_font(13),
            command=self.handle_click,
        )
        self.page_key = page_key
        self.on_select = on_select

    def handle_click(self):
        self.on_select(self.page_key)

    def set_active(self, active):
        """Выделяет кнопку открытой страницы."""
        if active:
            self.configure(fg_color=theme.NAV_ACTIVE, text_color=theme.ACCENT, font=theme.make_font(13, True))
        else:
            self.configure(fg_color="transparent", text_color=theme.TEXT, font=theme.make_font(13))
