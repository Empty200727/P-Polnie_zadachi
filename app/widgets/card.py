"""Карточка - рамка со скруглёнными углами и необязательным заголовком."""

import customtkinter as ctk

from app import theme


class Card(ctk.CTkFrame):

    def __init__(self, master, title=None):
        super().__init__(master, fg_color=theme.CARD, corner_radius=14,
                         border_width=1, border_color=theme.CARD_BORDER)
        self.title_label = None
        if title is not None:
            self.title_label = ctk.CTkLabel(self, text=title, font=theme.make_font(14, True),
                                            text_color=theme.TEXT, anchor="w")
            self.title_label.pack(fill="x", padx=16, pady=(12, 4))

    def add_text(self, text, wrap_width=300, muted=True):
        """Добавляет абзац текста в карточку."""
        color = theme.TEXT
        if muted:
            color = theme.TEXT_MUTED
        label = ctk.CTkLabel(self, text=text, font=theme.make_font(12), text_color=color,
                             justify="left", anchor="w", wraplength=wrap_width)
        label.pack(fill="x", padx=16, pady=(2, 10))
        return label
