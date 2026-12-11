"""Заголовок страницы: название, подзаголовок и цветные «бейджи»."""

import customtkinter as ctk

from app import theme


class PageHeader(ctk.CTkFrame):

    def __init__(self, master, title, subtitle, badges):
        """badges - список пар (текст, цвет), цвет - пара (светлый, тёмный)."""
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)

        title_label = ctk.CTkLabel(self, text=title, font=theme.make_font(24, True),
                                   text_color=theme.TEXT, anchor="w")
        title_label.grid(row=0, column=0, sticky="w")

        badge_frame = ctk.CTkFrame(self, fg_color="transparent")
        badge_frame.grid(row=0, column=1, sticky="e")
        for badge in badges:
            badge_label = ctk.CTkLabel(badge_frame, text="  " + badge[0] + "  ", font=theme.make_font(12, True),
                                       text_color="#FFFFFF", fg_color=badge[1], corner_radius=10, height=26)
            badge_label.pack(side="left", padx=(6, 0))

        if subtitle is not None and subtitle != "":
            subtitle_label = ctk.CTkLabel(self, text=subtitle, font=theme.make_font(13),
                                          text_color=theme.TEXT_MUTED, anchor="w", justify="left")
            subtitle_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 2))
