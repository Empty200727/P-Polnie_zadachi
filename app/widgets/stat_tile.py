"""Плитка с показателем: подпись сверху, крупное значение снизу."""

import customtkinter as ctk

from app import theme


class StatTile(ctk.CTkFrame):

    def __init__(self, master, title):
        super().__init__(master, fg_color=theme.CARD, corner_radius=12,
                         border_width=1, border_color=theme.CARD_BORDER)
        self.title_label = ctk.CTkLabel(self, text=title, font=theme.make_font(11),
                                        text_color=theme.TEXT_MUTED, anchor="w")
        self.title_label.pack(fill="x", padx=12, pady=(8, 0))
        self.value_label = ctk.CTkLabel(self, text="—", font=theme.make_font(18, True),
                                        text_color=theme.TEXT, anchor="w")
        self.value_label.pack(fill="x", padx=12, pady=(0, 8))

    def set_title(self, title):
        self.title_label.configure(text=title)

    def set_value(self, text, color=None):
        """Задаёт значение; color - пара цветов или None (обычный цвет текста)."""
        if color is None:
            color = theme.TEXT
        self.value_label.configure(text=text, text_color=color)

    def clear(self):
        self.set_value("—")
