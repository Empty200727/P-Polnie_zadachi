"""
Страница «Тестирование»: запуск контрольных примеров.

Для каждого примера показываются входные данные, ожидаемый и полученный
результат. Щелчок по строке таблицы открывает подробности.
"""

import customtkinter as ctk

from app import theme
from app.pages.base_page import BasePage
from app.pages.algorithm_page import BADGE_P, BADGE_COMPLEXITY
from app.widgets.page_header import PageHeader
from app.widgets.stat_tile import StatTile
from app.widgets.data_table import DataTable
from app.widgets.card import Card
from core.control_examples import get_control_examples
from core.analysis.benchmark import format_seconds


class TestingPage(BasePage):

    def __init__(self, master, app):
        super().__init__(master, app)
        self.examples = get_control_examples()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = PageHeader(self, "Тестирование",
                            "Контрольные примеры с заранее посчитанными ответами: ожидаемый и полученный результат",
                            [("контрольные примеры", BADGE_P), (str(len(self.examples)) + " тестов", BADGE_COMPLEXITY)])
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 10))

        self.build_summary()
        self.build_table_and_details()
        self.show_table()

    def build_summary(self):
        summary = ctk.CTkFrame(self, fg_color="transparent")
        summary.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 10))
        for i in range(4):
            summary.grid_columnconfigure(i, weight=1, uniform="tiles")
        titles = ["Всего примеров", "Пройдено", "Не пройдено", "Общее время"]
        self.tiles = []
        for i in range(4):
            tile = StatTile(summary, titles[i])
            tile.grid(row=0, column=i, sticky="ew", padx=(0, 8))
            self.tiles.append(tile)
        self.tiles[0].set_value(str(len(self.examples)))
        run_button = ctk.CTkButton(summary, text="Запустить все тесты", height=56, width=220, corner_radius=12,
                                   font=theme.make_font(15, True), fg_color=theme.ACCENT,
                                   hover_color=theme.ACCENT_HOVER, command=self.run_all)
        run_button.grid(row=0, column=4, sticky="e")

    def build_table_and_details(self):
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=0, minsize=380)
        body.grid_rowconfigure(0, weight=1)

        columns = ["№", "Задача", "Что проверяется", "Ожидается", "Получено", "Статус"]
        widths = [24, 90, 170, 140, 140, 50]
        self.table = DataTable(body, columns, widths, self.show_details)
        self.table.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        details = Card(body, "Подробности примера")
        details.grid(row=0, column=1, sticky="nsew")
        self.details_title = ctk.CTkLabel(details, text="Выберите строку таблицы", font=theme.make_font(13, True),
                                          text_color=theme.ACCENT, anchor="w", justify="left", wraplength=340)
        self.details_title.pack(fill="x", padx=16, pady=(0, 6))
        self.input_box = self.add_box(details, "Входные данные", 200)
        self.expected_box = self.add_box(details, "Ожидаемый результат", 50)
        self.actual_box = self.add_box(details, "Полученный результат", 50)
        self.status_label = ctk.CTkLabel(details, text="", font=theme.make_font(14, True), anchor="w")
        self.status_label.pack(fill="x", padx=16, pady=(4, 12))

    def add_box(self, parent, title, height):
        label = ctk.CTkLabel(parent, text=title, font=theme.make_font(12), text_color=theme.TEXT_MUTED, anchor="w")
        label.pack(fill="x", padx=16, pady=(4, 0))
        box = ctk.CTkTextbox(parent, height=height, font=theme.make_mono_font(12), fg_color=theme.INPUT_BACKGROUND,
                             text_color=theme.TEXT, corner_radius=8, wrap="word")
        box.pack(fill="both", expand=height > 100, padx=16, pady=(2, 4))
        box.configure(state="disabled")
        return box

    def set_box_text(self, box, text):
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.configure(state="disabled")

    def short_text(self, text):
        if text is None:
            return "—"
        if len(text) > 60:
            return text[:58] + "…"
        return text

    def show_table(self):
        rows = []
        colors = []
        for example in self.examples:
            if example.passed is None:
                status = "—"
                color = None
            elif example.passed:
                status = "✓"
                color = theme.SUCCESS
            else:
                status = "✗"
                color = theme.DANGER
            rows.append([str(example.number), example.problem, example.description,
                         self.short_text(example.expected), self.short_text(example.actual), status])
            colors.append(color)
        self.table.set_rows(rows, colors)

    def run_all(self):
        passed = 0
        total_seconds = 0.0
        for example in self.examples:
            if example.run():
                passed = passed + 1
            total_seconds = total_seconds + example.seconds
        failed = len(self.examples) - passed
        self.tiles[1].set_value(str(passed), theme.SUCCESS)
        if failed == 0:
            self.tiles[2].set_value("0", theme.SUCCESS)
        else:
            self.tiles[2].set_value(str(failed), theme.DANGER)
        self.tiles[3].set_value(format_seconds(total_seconds))
        self.show_table()
        self.table.select_row(0)

    def show_details(self, row_index):
        example = self.examples[row_index]
        self.details_title.configure(text="Пример №" + str(example.number) + ". " + example.problem + ": " +
                                     example.description)
        self.set_box_text(self.input_box, example.input_text)
        self.set_box_text(self.expected_box, example.expected)
        if example.actual is None:
            self.set_box_text(self.actual_box, "Тест ещё не запускался")
            self.status_label.configure(text="")
        else:
            self.set_box_text(self.actual_box, example.actual)
            if example.passed:
                self.status_label.configure(text="✓ Результат совпадает с ожидаемым", text_color=theme.SUCCESS)
            else:
                self.status_label.configure(text="✗ Результат отличается от ожидаемого", text_color=theme.DANGER)
