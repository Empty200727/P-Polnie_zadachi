"""
Шаблон страницы алгоритма.

Расположение элементов:
    ┌──────────────────────── заголовок ────────────────────────┐
    │ входные данные     │                                       │
    │ [Решить]           │          рисунок шага                 │
    │ показатели         │                                       │
    │ о задаче           │ [« ‹ Пуск › »] ─────────── шаг 3 из 9 │
    │                    │ журнал шагов                          │
    └────────────────────┴───────────────────────────────────────┘

Конкретная страница наследует AlgorithmPage и переопределяет методы:
    get_title, get_subtitle, get_badges, get_examples_folder, get_input_hint,
    get_info_text, generate_random_text, solve, draw_step, get_stats.
"""

import customtkinter as ctk

from app import theme
from app.pages.base_page import BasePage
from app.widgets.page_header import PageHeader
from app.widgets.input_editor import InputEditor
from app.widgets.plot_view import PlotView
from app.widgets.step_player import StepPlayer
from app.widgets.log_view import LogView
from app.widgets.stat_tile import StatTile
from app.widgets.card import Card
from app.widgets.dialogs import show_error
from visualization.graph_drawer import draw_message

# Цвета «бейджей» в заголовках страниц
BADGE_P = ("#1E9E6A", "#22B07D")
BADGE_P_COMPLETE = ("#5B4BDB", "#7C6CF2")
BADGE_COMPLEXITY = ("#475569", "#475569")
BADGE_NP = ("#D64545", "#E85A5A")


class AlgorithmPage(BasePage):

    def __init__(self, master, app):
        super().__init__(master, app)
        self.result = None
        self.random_seed = 0
        self.current_step = -1

        self.grid_columnconfigure(0, weight=0, minsize=350)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = PageHeader(self, self.get_title(), self.get_subtitle(), self.get_badges())
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(18, 10))

        self.build_left_panel()
        self.build_right_panel()
        # Сразу решаем первый пример, чтобы страница не была пустой
        self.solve_first_example()

    # ----- Построение интерфейса -----

    def build_left_panel(self):
        left = ctk.CTkFrame(self, fg_color="transparent", width=350)
        left.grid(row=1, column=0, sticky="nsew", padx=(24, 12), pady=(0, 20))
        # Ширина панели не зависит от длины подписей внутри неё
        left.grid_propagate(False)
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(0, weight=1)

        self.editor = InputEditor(left, "Входные данные", self.get_examples_folder(),
                                  self.get_input_hint(), self.handle_random)
        self.editor.grid(row=0, column=0, sticky="nsew")

        self.solve_button = ctk.CTkButton(left, text="Решить", height=42, corner_radius=10,
                                          font=theme.make_font(15, True), fg_color=theme.ACCENT,
                                          hover_color=theme.ACCENT_HOVER, command=self.handle_solve)
        self.solve_button.grid(row=1, column=0, sticky="ew", pady=(10, 10))

        tiles_frame = ctk.CTkFrame(left, fg_color="transparent")
        tiles_frame.grid(row=2, column=0, sticky="ew")
        tiles_frame.grid_columnconfigure(0, weight=1, uniform="tiles")
        tiles_frame.grid_columnconfigure(1, weight=1, uniform="tiles")
        self.tiles = []
        for i in range(4):
            tile = StatTile(tiles_frame, "—")
            tile.grid(row=i // 2, column=i % 2, sticky="ew", padx=3, pady=3)
            self.tiles.append(tile)

        info_card = Card(left, "О задаче")
        info_card.grid(row=3, column=0, sticky="ew", pady=(8, 0))
        info_card.add_text(self.get_info_text(), wrap_width=310)

    def build_right_panel(self):
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=1, column=1, sticky="nsew", padx=(0, 24), pady=(0, 20))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=1)

        self.plot = PlotView(right)
        self.plot.grid(row=0, column=0, sticky="nsew")
        self.plot.set_redraw_callback(self.draw_current)

        self.player = StepPlayer(right, self.handle_step_change)
        self.player.grid(row=1, column=0, sticky="ew", pady=(10, 10))

        self.log = LogView(right, "Журнал шагов", self.handle_log_click)
        self.log.configure(height=150)
        self.log.grid(row=2, column=0, sticky="ew")
        self.log.grid_propagate(False)

    # ----- Обработчики событий -----

    def handle_random(self):
        self.random_seed = self.random_seed + 1
        return self.generate_random_text(self.random_seed)

    def solve_first_example(self):
        if self.editor.get_text() == "":
            return
        try:
            result = self.solve(self.editor.get_text())
        except ValueError:
            return
        self.show_result(result)

    def handle_solve(self):
        text = self.editor.get_text()
        try:
            result = self.solve(text)
        except ValueError as error:
            show_error(str(error))
            return
        self.show_result(result)

    def show_result(self, result):
        self.result = result
        self.log.set_lines(result.get_descriptions())
        self.update_stats()
        # Сразу показываем итог; кнопками можно пройти все шаги с начала
        self.player.set_step_count(result.get_step_count(), result.get_step_count() - 1)

    def handle_step_change(self, index):
        self.current_step = index
        self.log.highlight_line(index)
        self.draw_current()

    def handle_log_click(self, index):
        self.player.stop()
        self.player.go_to(index)

    def update_stats(self):
        stats = self.get_stats(self.result)
        for i in range(len(self.tiles)):
            if i < len(stats):
                self.tiles[i].set_title(stats[i][0])
                self.tiles[i].set_value(stats[i][1], stats[i][2])
            else:
                self.tiles[i].set_title("—")
                self.tiles[i].clear()

    def draw_current(self):
        axes = self.plot.new_axes()
        palette = theme.get_palette()
        if self.result is None or self.current_step < 0:
            draw_message(axes, "Выберите пример или введите свои данные\nи нажмите «Решить»", palette)
        else:
            step = self.result.steps[self.current_step]
            self.draw_step(axes, palette, step)
        self.plot.refresh_drawing()

    def redraw(self):
        if self.result is not None and self.current_step >= 0:
            self.log.highlight_line(self.current_step)
        self.draw_current()

    def on_hide(self):
        self.player.stop()

    # ----- Методы, которые переопределяют конкретные страницы -----

    def get_title(self):
        return "Алгоритм"

    def get_subtitle(self):
        return ""

    def get_badges(self):
        return []

    def get_examples_folder(self):
        return ""

    def get_input_hint(self):
        return ""

    def get_info_text(self):
        return ""

    def generate_random_text(self, seed):
        return None

    def solve(self, text):
        """Разбирает текст, запускает алгоритм и возвращает AlgorithmResult."""
        raise ValueError("Метод solve не реализован")

    def draw_step(self, axes, palette, step):
        """Рисует состояние алгоритма на шаге step."""
        pass

    def get_stats(self, result):
        """Список из 4 троек (подпись, значение, цвет или None)."""
        return []
