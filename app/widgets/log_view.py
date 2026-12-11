"""
Журнал шагов алгоритма. Текущий шаг подсвечивается, щелчок по строке
переходит к этому шагу.
"""

import customtkinter as ctk

from app import theme


class LogView(ctk.CTkFrame):

    def __init__(self, master, title, on_line_click):
        super().__init__(master, fg_color=theme.CARD, corner_radius=12,
                         border_width=1, border_color=theme.CARD_BORDER)
        self.on_line_click = on_line_click
        self.line_count = 0
        self.highlighted = -1

        header = ctk.CTkLabel(self, text=title, font=theme.make_font(13, True), text_color=theme.TEXT, anchor="w")
        header.pack(fill="x", padx=14, pady=(8, 0))
        self.textbox = ctk.CTkTextbox(self, font=theme.make_mono_font(12), wrap="word",
                                      fg_color=theme.INPUT_BACKGROUND, text_color=theme.TEXT,
                                      corner_radius=8, activate_scrollbars=True)
        self.textbox.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        self.textbox.configure(state="disabled")
        self.textbox.bind("<Button-1>", self.handle_click)

    def set_lines(self, lines):
        """Показывает список строк журнала (с номерами)."""
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        for i in range(len(lines)):
            prefix = str(i + 1) + ". "
            if i < 9:
                prefix = " " + prefix
            self.textbox.insert("end", prefix + lines[i] + "\n")
        self.textbox.configure(state="disabled")
        self.line_count = len(lines)
        self.highlighted = -1

    def set_text(self, text):
        """Показывает произвольный текст без номеров строк."""
        self.textbox.configure(state="normal")
        self.textbox.delete("1.0", "end")
        self.textbox.insert("end", text)
        self.textbox.configure(state="disabled")
        self.line_count = 0
        self.highlighted = -1

    def highlight_line(self, index):
        """Подсвечивает строку с номером index (с нуля) и прокручивает к ней."""
        self.textbox.tag_remove("current", "1.0", "end")
        if index < 0 or index >= self.line_count:
            return
        self.textbox.tag_config("current", background=theme.pick_color(theme.ACCENT_SOFT),
                                foreground=theme.pick_color(theme.ACCENT))
        start = str(index + 1) + ".0"
        end = str(index + 2) + ".0"
        self.textbox.tag_add("current", start, end)
        self.textbox.see(start)
        self.highlighted = index

    def handle_click(self, event):
        if self.line_count == 0 or self.on_line_click is None:
            return
        position = self.textbox.index("@" + str(event.x) + "," + str(event.y))
        line_number = int(position.split(".")[0]) - 1
        if line_number >= 0 and line_number < self.line_count:
            self.on_line_click(line_number)
