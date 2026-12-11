"""
Простая таблица на основе прокручиваемой рамки.
Строки можно выделять щелчком (вызывается on_row_click).
"""

import customtkinter as ctk

from app import theme


class DataTable(ctk.CTkScrollableFrame):

    def __init__(self, master, columns, widths, on_row_click=None):
        super().__init__(master, fg_color=theme.CARD, corner_radius=12,
                         border_width=1, border_color=theme.CARD_BORDER)
        self.columns = columns
        self.widths = widths
        self.on_row_click = on_row_click
        self.row_widgets = []
        self.selected_row = -1

        for column in range(len(columns)):
            header = ctk.CTkLabel(self, text=columns[column], font=theme.make_font(12, True),
                                  text_color=theme.TEXT_MUTED, anchor="w", width=widths[column])
            header.grid(row=0, column=column, sticky="w", padx=6, pady=(6, 6))

    def set_rows(self, rows, colors=None):
        """
        rows - список строк, строка - список текстов ячеек.
        colors - список цветов текста (пары) для каждой строки или None.
        """
        for widgets in self.row_widgets:
            for widget in widgets:
                widget.destroy()
        self.row_widgets = []
        self.selected_row = -1

        for row_index in range(len(rows)):
            widgets = []
            for column in range(len(self.columns)):
                text_color = theme.TEXT
                if colors is not None and colors[row_index] is not None and column == len(self.columns) - 1:
                    text_color = colors[row_index]
                cell = ctk.CTkLabel(self, text=rows[row_index][column], font=theme.make_font(12),
                                    text_color=text_color, anchor="w", justify="left",
                                    width=self.widths[column], wraplength=self.widths[column] - 6,
                                    corner_radius=6)
                cell.grid(row=row_index + 1, column=column, sticky="nsew", padx=6, pady=3)
                cell.bind("<Button-1>", self.make_click_handler(row_index))
                widgets.append(cell)
            self.row_widgets.append(widgets)

    def make_click_handler(self, row_index):
        """Создаёт обработчик щелчка для строки (объект хранит номер строки)."""
        return RowClickHandler(self, row_index).handle

    def select_row(self, row_index):
        if self.selected_row >= 0 and self.selected_row < len(self.row_widgets):
            for widget in self.row_widgets[self.selected_row]:
                widget.configure(fg_color="transparent")
        self.selected_row = row_index
        for widget in self.row_widgets[row_index]:
            widget.configure(fg_color=theme.ACCENT_SOFT)
        if self.on_row_click is not None:
            self.on_row_click(row_index)


class RowClickHandler:
    """Запоминает номер строки таблицы и выделяет её при щелчке."""

    def __init__(self, table, row_index):
        self.table = table
        self.row_index = row_index

    def handle(self, event):
        self.table.select_row(self.row_index)
