"""
Страница «Параллелизм: P и NC».

Сравниваются две схемы с одинаковой работой W = n - 1:
    дерево   - глубина ⌈log₂ n⌉, хорошо распараллеливается (как задачи из NC);
    цепочка  - глубина n - 1, каждый гейт ждёт предыдущий (как P-полные задачи).
"""

import customtkinter as ctk

from app import theme
from app.pages.base_page import BasePage
from app.pages.algorithm_page import BADGE_P_COMPLETE, BADGE_P
from app.widgets.page_header import PageHeader
from app.widgets.plot_view import PlotView
from app.widgets.step_player import StepPlayer
from app.widgets.stat_tile import StatTile
from app.widgets.card import Card
from core.analysis.generators import generate_tree_circuit, generate_chain_circuit, generate_random_circuit
from core.parallel.parallel_simulator import simulate, build_schedule, speedup_table
from core.p_complete.circuit_value import evaluate_circuit
from visualization.parallel_scenes import draw_parallel_tact
from visualization.charts import draw_parallel_time_chart, draw_speedup_chart

CIRCUIT_TREE = "Дерево (NC)"
CIRCUIT_CHAIN = "Цепочка"
CIRCUIT_RANDOM = "Случайная"
PROCESSOR_COUNTS = [1, 2, 4, 8, 16, 32, 64]


class ParallelPage(BasePage):

    def __init__(self, master, app):
        super().__init__(master, app)
        self.circuit = None
        self.values = None
        self.schedule = []
        self.tact = 0

        self.grid_columnconfigure(0, weight=0, minsize=350)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = PageHeader(self, "Параллелизм: P и NC",
                            "Почему P-полные задачи плохо распараллеливаются: время ограничено глубиной схемы",
                            [("NC ⊆ P", BADGE_P), ("T_p ≥ D", BADGE_P_COMPLETE)])
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(18, 10))

        self.build_left_panel()
        self.build_right_panel()
        self.rebuild()

    def build_left_panel(self):
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=1, column=0, sticky="nsew", padx=(24, 12), pady=(0, 20))
        left.grid_columnconfigure(0, weight=1)

        settings = Card(left, "Параметры")
        settings.grid(row=0, column=0, sticky="ew")

        self.add_caption(settings, "Число входов схемы n")
        self.size_selector = ctk.CTkSegmentedButton(settings, values=["8", "16", "32", "64"], font=theme.make_font(13),
                                                    command=self.handle_change, selected_color=theme.ACCENT,
                                                    selected_hover_color=theme.ACCENT_HOVER)
        self.size_selector.set("16")
        self.size_selector.pack(fill="x", padx=16, pady=(0, 10))

        self.processors_caption = self.add_caption(settings, "Число процессоров p = 4")
        self.processor_slider = ctk.CTkSlider(settings, from_=0, to=6, number_of_steps=6, command=self.handle_slider,
                                              button_color=theme.ACCENT, progress_color=theme.ACCENT,
                                              button_hover_color=theme.ACCENT_HOVER)
        self.processor_slider.set(2)
        self.processor_slider.pack(fill="x", padx=16, pady=(0, 10))

        self.add_caption(settings, "Схема для пошагового просмотра")
        self.circuit_selector = ctk.CTkSegmentedButton(settings, values=[CIRCUIT_TREE, CIRCUIT_CHAIN, CIRCUIT_RANDOM],
                                                       font=theme.make_font(12), command=self.handle_change,
                                                       selected_color=theme.ACCENT, selected_hover_color=theme.ACCENT_HOVER)
        self.circuit_selector.set(CIRCUIT_CHAIN)
        self.circuit_selector.pack(fill="x", padx=16, pady=(0, 14))

        tiles_frame = ctk.CTkFrame(left, fg_color="transparent")
        tiles_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        tiles_frame.grid_columnconfigure(0, weight=1, uniform="tiles")
        tiles_frame.grid_columnconfigure(1, weight=1, uniform="tiles")
        titles = ["Работа W (гейтов)", "Глубина D", "Время T_p (тактов)", "Ускорение S_p = W / T_p"]
        self.tiles = []
        for i in range(4):
            tile = StatTile(tiles_frame, titles[i])
            tile.grid(row=i // 2, column=i % 2, sticky="ew", padx=3, pady=3)
            self.tiles.append(tile)

        self.conclusion_card = Card(left, "Вывод")
        self.conclusion_card.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        self.conclusion_label = self.conclusion_card.add_text("", wrap_width=310, muted=False)

    def add_caption(self, card, text):
        label = ctk.CTkLabel(card, text=text, font=theme.make_font(12), text_color=theme.TEXT_MUTED, anchor="w")
        label.pack(fill="x", padx=16, pady=(4, 2))
        return label

    def build_right_panel(self):
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=1, column=1, sticky="nsew", padx=(0, 24), pady=(0, 20))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=3)
        right.grid_rowconfigure(2, weight=2)

        self.circuit_plot = PlotView(right)
        self.circuit_plot.grid(row=0, column=0, sticky="nsew")
        self.circuit_plot.set_redraw_callback(self.draw_circuit)
        self.player = StepPlayer(right, self.handle_tact_change)
        self.player.grid(row=1, column=0, sticky="ew", pady=10)
        self.chart_plot = PlotView(right)
        self.chart_plot.grid(row=2, column=0, sticky="nsew")
        self.chart_plot.set_redraw_callback(self.draw_charts)

    # ----- Обработчики -----

    def get_processors(self):
        return PROCESSOR_COUNTS[int(round(self.processor_slider.get()))]

    def handle_slider(self, value):
        self.processors_caption.configure(text="Число процессоров p = " + str(self.get_processors()))
        self.rebuild()

    def handle_change(self, value):
        self.rebuild()

    def handle_tact_change(self, index):
        self.tact = index
        self.draw_circuit()

    def build_circuit(self, kind, size):
        if kind == CIRCUIT_TREE:
            return generate_tree_circuit(size, 1)
        if kind == CIRCUIT_CHAIN:
            return generate_chain_circuit(size, 1)
        return generate_random_circuit(max(2, size // 2), size, 1)

    def rebuild(self):
        """Пересчитывает схему, расписание и графики после изменения параметров."""
        size = int(self.size_selector.get())
        processors = self.get_processors()
        self.circuit = self.build_circuit(self.circuit_selector.get(), size)
        self.values = evaluate_circuit(self.circuit, False).details["values"]
        self.schedule = build_schedule(self.circuit, processors)

        stats = simulate(self.circuit, processors)
        self.tiles[0].set_value(str(stats["work"]))
        self.tiles[1].set_value(str(stats["depth"]), theme.ACCENT)
        self.tiles[2].set_value(str(stats["time"]), theme.WARNING)
        speedup_color = theme.SUCCESS
        if stats["speedup"] < 1.5:
            speedup_color = theme.DANGER
        self.tiles[3].set_value(str(round(stats["speedup"], 2)) + "×", speedup_color)
        self.conclusion_label.configure(text=self.make_conclusion(stats))

        # Шаги просмотра: такт 0 (только входы) и все такты расписания
        self.player.set_step_count(len(self.schedule) + 1, len(self.schedule))
        self.draw_charts()

    def make_conclusion(self, stats):
        kind = self.circuit_selector.get()
        text = ("W = " + str(stats["work"]) + ", D = " + str(stats["depth"]) + ", p = " + str(stats["processors"]) +
                ": T_p = " + str(stats["time"]) + " тактов, граница Брента W/p + D = " +
                str(round(stats["brent_bound"], 1)) + ". ")
        if kind == CIRCUIT_CHAIN:
            text = text + ("В цепочке каждый гейт ждёт предыдущий, поэтому T_p = D при любом p: "
                           "добавление процессоров ничего не даёт. Так ведут себя P-полные задачи.")
        elif kind == CIRCUIT_TREE:
            text = text + ("Дерево имеет глубину log₂ n, и при p ≈ n время падает до D: "
                           "так устроены задачи из класса NC.")
        else:
            text = text + "У случайной схемы ускорение ограничено её глубиной и шириной уровней."
        return text

    def draw_circuit(self):
        axes = self.circuit_plot.new_axes()
        palette = theme.get_palette()
        draw_parallel_tact(axes, self.circuit, self.values, self.schedule, self.tact, self.get_processors(), palette)
        if self.circuit.get_size() > 70:
            self.circuit_plot.refresh_chart()
        else:
            self.circuit_plot.refresh_drawing()

    def draw_charts(self):
        size = int(self.size_selector.get())
        tree = generate_tree_circuit(size, 1)
        chain = generate_chain_circuit(size, 1)
        tree_rows = speedup_table(tree, PROCESSOR_COUNTS)
        chain_rows = speedup_table(chain, PROCESSOR_COUNTS)
        tree_times = []
        chain_times = []
        tree_speedups = []
        chain_speedups = []
        for i in range(len(PROCESSOR_COUNTS)):
            tree_times.append(tree_rows[i]["time"])
            chain_times.append(chain_rows[i]["time"])
            tree_speedups.append(tree_rows[i]["speedup"])
            chain_speedups.append(chain_rows[i]["speedup"])

        axes_list = self.chart_plot.new_axes_row(2)
        palette = theme.get_palette()
        draw_parallel_time_chart(axes_list[0], PROCESSOR_COUNTS, tree_times, chain_times,
                                 tree.get_depth(), chain.get_depth(), palette)
        draw_speedup_chart(axes_list[1], PROCESSOR_COUNTS, tree_speedups, chain_speedups, palette)
        self.chart_plot.refresh_chart()

    def redraw(self):
        self.draw_circuit()
        self.draw_charts()

    def on_hide(self):
        self.player.stop()
