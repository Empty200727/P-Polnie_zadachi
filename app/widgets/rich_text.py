"""
Форматированный текст для теоретических разделов.

Содержимое задаётся списком блоков - пар (вид, текст):
    ("title", "Заголовок")          крупный заголовок
    ("h2", "Подзаголовок")
    ("p", "Абзац с **жирным** текстом")
    ("formula", "P = ⋃ DTIME(n^k)") формула на цветном фоне
    ("bullets", ["пункт 1", "пункт 2"])
    ("note", "Замечание")           выделенное замечание
"""

import tkinter
import customtkinter as ctk

from app import theme


class RichTextView(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color=theme.CARD, corner_radius=14,
                         border_width=1, border_color=theme.CARD_BORDER)
        self.text = tkinter.Text(self, wrap="word", borderwidth=0, highlightthickness=0,
                                 padx=26, pady=16, cursor="arrow")
        self.scrollbar = ctk.CTkScrollbar(self, command=self.text.yview)
        self.text.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y", padx=(0, 6), pady=10)
        self.text.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=10)
        self.blocks = []

    def set_blocks(self, blocks):
        self.blocks = blocks
        self.render()

    def configure_tags(self):
        """Настраивает шрифты и цвета для всех видов блоков."""
        family = theme.FONT_SETTINGS["family"]
        mono = theme.FONT_SETTINGS["mono"]
        text_color = theme.pick_color(theme.TEXT)
        muted = theme.pick_color(theme.TEXT_MUTED)
        accent = theme.pick_color(theme.ACCENT)
        soft = theme.pick_color(theme.ACCENT_SOFT)
        background = theme.pick_color(theme.CARD)

        self.text.configure(bg=background, fg=text_color, insertbackground=text_color,
                            selectbackground=soft, selectforeground=text_color)
        self.text.tag_config("title", font=(family, 19, "bold"), foreground=accent, spacing1=4, spacing3=10)
        self.text.tag_config("h2", font=(family, 14, "bold"), foreground=text_color, spacing1=14, spacing3=6)
        self.text.tag_config("p", font=(family, 11), foreground=text_color, spacing1=2, spacing3=8)
        self.text.tag_config("p_bold", font=(family, 11, "bold"), foreground=text_color, spacing1=2, spacing3=8)
        self.text.tag_config("formula", font=(mono, 11), foreground=accent, background=soft,
                             lmargin1=20, lmargin2=20, rmargin=20, spacing1=6, spacing3=6)
        self.text.tag_config("bullet", font=(family, 11), foreground=text_color,
                             lmargin1=14, lmargin2=34, spacing1=1, spacing3=4)
        self.text.tag_config("bullet_bold", font=(family, 11, "bold"), foreground=text_color,
                             lmargin1=14, lmargin2=34, spacing1=1, spacing3=4)
        self.text.tag_config("note", font=(family, 11, "italic"), foreground=muted,
                             lmargin1=20, lmargin2=20, spacing1=6, spacing3=10)

    def insert_marked_text(self, text, normal_tag, bold_tag):
        """Вставляет текст, в котором фрагменты между ** выделяются жирным."""
        parts = text.split("**")
        for i in range(len(parts)):
            if i % 2 == 0:
                self.text.insert("end", parts[i], normal_tag)
            else:
                self.text.insert("end", parts[i], bold_tag)

    def render(self):
        self.configure_tags()
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        for block in self.blocks:
            kind = block[0]
            content = block[1]
            if kind == "title":
                self.text.insert("end", content + "\n", "title")
            elif kind == "h2":
                self.text.insert("end", content + "\n", "h2")
            elif kind == "p":
                self.insert_marked_text(content, "p", "p_bold")
                self.text.insert("end", "\n", "p")
            elif kind == "formula":
                self.text.insert("end", content + "\n", "formula")
            elif kind == "bullets":
                for item in content:
                    self.text.insert("end", "•  ", "bullet")
                    self.insert_marked_text(item, "bullet", "bullet_bold")
                    self.text.insert("end", "\n", "bullet")
            elif kind == "note":
                self.text.insert("end", content + "\n", "note")
        self.text.configure(state="disabled")

    def apply_theme(self):
        self.render()
