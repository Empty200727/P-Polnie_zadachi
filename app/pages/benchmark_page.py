"""
Страница «Анализ сложности».

Алгоритмы запускаются на входах растущего размера. По результатам
строится график и оценивается степень полинома k в зависимости T(n) ≈ c·n^k
(для перебора SAT - основание экспоненты a в T(n) ≈ c·aⁿ).
"""

import customtkinter as ctk

from app import theme
from app.pages.base_page import BasePage
from app.pages.algorithm_page import BADGE_P, BADGE_P_COMPLETE, BADGE_NP
from app.widgets.page_header import PageHeader
from app.widgets.plot_view import PlotView
from app.widgets.card import Card
from app.widgets.data_table import DataTable
from core.analysis.benchmark import get_benchmark_tasks, measure, get_sizes, get_seconds, get_operations, format_seconds
from core.analysis.complexity_fit import estimate_polynomial_degree, estimate_exponential_base, scale_reference_curve
from visualization.charts import draw_benchmark_chart
from visualization.graph_drawer import draw_message

METRIC_OPERATIONS = "Операции"
METRIC_TIME = "Время"
SCALE_LOG = "Логарифмическая"
SCALE_LINEAR = "Обычная"
DEFAULT_SELECTED = ["dijkstra", "cvp", "horn", "flow", "cyk"]


class BenchmarkPage(BasePage):

    def __init__(self, master, app):
        super().__init__(master, app)
        self.tasks = get_benchmark_tasks()
        self.checkboxes = []
        self.results = {}  # ключ задачи -> список замеров

        self.grid_columnconfigure(0, weight=0, minsize=350)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = PageHeader(self, "Анализ сложности",
                            "Замеры времени и числа операций на входах растущего размера, оценка степени полинома",
                            [("P", BADGE_P), ("P-полные", BADGE_P_COMPLETE), ("NP-полная", BADGE_NP)])
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(18, 10))

        self.build_left_panel()
        self.build_right_panel()

    def build_left_panel(self):
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=1, column=0, sticky="nsew", padx=(24, 12), pady=(0, 20))
        left.grid_columnconfigure(0, weight=1)

        choice = Card(left, "Алгоритмы")
        choice.grid(row=0, column=0, sticky="ew")
        current_group = None
        for task in self.tasks:
            if task.group != current_group:
                current_group = task.group
                group_label = ctk.CTkLabel(choice, text=self.get_group_title(task.group), font=theme.make_font(11, True),
                                           text_color=theme.TEXT_MUTED, anchor="w")
                group_label.pack(fill="x", padx=16, pady=(6, 0))
            checkbox = ctk.CTkCheckBox(choice, text=task.name + "   " + task.complexity, font=theme.make_font(12),
                                       text_color=theme.TEXT, fg_color=theme.ACCENT, hover_color=theme.ACCENT_HOVER,
                                       checkbox_width=18, checkbox_height=18, border_width=2)
            if task.key in DEFAULT_SELECTED:
                checkbox.select()
            checkbox.pack(fill="x", padx=20, pady=2)
            self.checkboxes.append(checkbox)
        ctk.CTkLabel(choice, text="", height=4).pack()

        options = Card(left, "Отображение")
        options.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        self.metric_selector = ctk.CTkSegmentedButton(options, values=[METRIC_OPERATIONS, METRIC_TIME],
                                                      font=theme.make_font(12), command=self.handle_view_change,
                                                      selected_color=theme.ACCENT, selected_hover_color=theme.ACCENT_HOVER)
        self.metric_selector.set(METRIC_OPERATIONS)
        self.metric_selector.pack(fill="x", padx=16, pady=(2, 6))
        self.scale_selector = ctk.CTkSegmentedButton(options, values=[SCALE_LOG, SCALE_LINEAR],
                                                     font=theme.make_font(12), command=self.handle_view_change,
                                                     selected_color=theme.ACCENT, selected_hover_color=theme.ACCENT_HOVER)
        self.scale_selector.set(SCALE_LOG)
        self.scale_selector.pack(fill="x", padx=16, pady=(0, 14))

        self.run_button = ctk.CTkButton(left, text="Запустить замеры", height=42, corner_radius=10,
                                        font=theme.make_font(15, True), fg_color=theme.ACCENT,
                                        hover_color=theme.ACCENT_HOVER, command=self.handle_run)
        self.run_button.grid(row=2, column=0, sticky="ew", pady=(10, 6))
        self.progress = ctk.CTkProgressBar(left, progress_color=theme.ACCENT)
        self.progress.set(0)
        self.progress.grid(row=3, column=0, sticky="ew", pady=(2, 2))
        self.status_label = ctk.CTkLabel(left, text="Выберите алгоритмы и запустите замеры", font=theme.make_font(11),
                                         text_color=theme.TEXT_MUTED, anchor="w", wraplength=320, justify="left")
        self.status_label.grid(row=4, column=0, sticky="ew")

    def get_group_title(self, group):
        if group == "P":
            return "КЛАСС P"
        if group == "P-полная":
            return "P-ПОЛНЫЕ ЗАДАЧИ"
        return "ДЛЯ СРАВНЕНИЯ: NP-ПОЛНАЯ"

    def build_right_panel(self):
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=1, column=1, sticky="nsew", padx=(0, 24), pady=(0, 20))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=3)
        right.grid_rowconfigure(1, weight=2)

        self.plot = PlotView(right)
        self.plot.grid(row=0, column=0, sticky="nsew")
        self.plot.set_redraw_callback(self.redraw)

        columns = ["Алгоритм", "Класс", "Теория", "Оценка по замерам", "Макс. n", "Время при макс. n"]
        widths = [110, 80, 150, 150, 70, 130]
        self.table = DataTable(right, columns, widths)
        self.table.grid(row=1, column=0, sticky="nsew", pady=(10, 0))

    # ----- Обработчики -----

    def get_selected_tasks(self):
        selected = []
        for i in range(len(self.tasks)):
            if self.checkboxes[i].get() == 1:
                selected.append(self.tasks[i])
        return selected

    def handle_run(self):
        selected = self.get_selected_tasks()
        if len(selected) == 0:
            self.status_label.configure(text="Не выбран ни один алгоритм")
            return
        self.run_button.configure(state="disabled")
        self.results = {}
        total = 0
        for task in selected:
            total = total + len(task.sizes)
        done = 0
        for task in selected:
            measurements = []
            for size in task.sizes:
                self.status_label.configure(text="Замер: " + task.name + ", n = " + str(size))
                self.update()
                measurements.append(measure(task, size, 3, 7))
                done = done + 1
                self.progress.set(done / total)
            self.results[task.key] = measurements
        self.status_label.configure(text="Готово: выполнено замеров - " + str(total))
        self.run_button.configure(state="normal")
        self.update_table()
        self.redraw()

    def handle_view_change(self, value):
        self.redraw()

    def get_values(self, measurements):
        if self.metric_selector.get() == METRIC_TIME:
            return get_seconds(measurements)
        return get_operations(measurements)

    def estimate_text(self, task, measurements):
        sizes = get_sizes(measurements)
        values = self.get_values(measurements)
        if task.group == "NP-полная":
            base = estimate_exponential_base(sizes, values)
            return "≈ " + str(round(base, 2)) + "ⁿ (экспонента)"
        degree = estimate_polynomial_degree(sizes, values)
        return "≈ n^" + str(round(degree, 2))

    def update_table(self):
        rows = []
        colors = []
        for task in self.tasks:
            if task.key not in self.results:
                continue
            measurements = self.results[task.key]
            last = measurements[len(measurements) - 1]
            rows.append([task.name, task.group, task.complexity, self.estimate_text(task, measurements),
                         str(last.size), format_seconds(last.seconds)])
            colors.append(None)
        self.table.set_rows(rows, colors)

    def redraw(self):
        palette = theme.get_palette()
        axes = self.plot.new_axes()
        if len(self.results) == 0:
            draw_message(axes, "Нажмите «Запустить замеры»,\nчтобы построить графики роста времени работы", palette)
            self.plot.refresh_drawing()
            return
        series_list = []
        color_index = 0
        for task in self.tasks:
            if task.key not in self.results:
                color_index = color_index + 1
                continue
            measurements = self.results[task.key]
            sizes = get_sizes(measurements)
            values = self.get_values(measurements)
            reference = None
            name = task.name + " (" + self.estimate_text(task, measurements) + ")"
            if task.group != "NP-полная":
                degree = round(estimate_polynomial_degree(sizes, values))
                if degree >= 1:
                    reference = scale_reference_curve(sizes, values, degree)
            series_list.append({
                "name": name,
                "sizes": sizes,
                "values": values,
                "color": palette["series"][color_index % len(palette["series"])],
                "reference": reference,
            })
            color_index = color_index + 1

        if self.metric_selector.get() == METRIC_TIME:
            y_label = "Время, с"
            title = "Рост времени работы (пунктир - опорная кривая c·nᵏ)"
        else:
            y_label = "Число операций"
            title = "Рост числа операций (пунктир - опорная кривая c·nᵏ)"
        log_scale = self.scale_selector.get() == SCALE_LOG
        draw_benchmark_chart(axes, series_list, palette, log_scale, "Размер входа n", y_label, title)
        self.plot.refresh_chart()
