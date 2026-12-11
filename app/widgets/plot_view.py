"""
Область для рисунков matplotlib внутри окна customtkinter.

Используется объектно-ориентированный интерфейс matplotlib (Figure),
без модуля pyplot, поэтому рисунки разных страниц не мешают друг другу.
"""

import customtkinter as ctk
import matplotlib
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from app import theme

# Шрифт DejaVu Sans входит в matplotlib и содержит кириллицу и символы ∧ ∨ ¬ →
matplotlib.rcParams["font.family"] = "DejaVu Sans"
matplotlib.rcParams["axes.unicode_minus"] = False


class PlotView(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color=theme.CARD, corner_radius=14,
                         border_width=1, border_color=theme.CARD_BORDER)
        self.figure = Figure(figsize=(4, 3), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.configure(highlightthickness=0, borderwidth=0)
        self.canvas_widget.pack(fill="both", expand=True, padx=10, pady=10)

        # Функция страницы, которая перерисовывает рисунок при изменении размера окна
        self.redraw_callback = None
        self.resize_job = None
        self.last_size = (0, 0)
        self.canvas_widget.bind("<Configure>", self.handle_resize, add="+")

    def set_redraw_callback(self, callback):
        self.redraw_callback = callback

    def handle_resize(self, event):
        if self.redraw_callback is None:
            return
        if (event.width, event.height) == self.last_size:
            return
        self.last_size = (event.width, event.height)
        if self.resize_job is not None:
            self.after_cancel(self.resize_job)
        self.resize_job = self.after(150, self.run_redraw_callback)

    def run_redraw_callback(self):
        self.resize_job = None
        if self.winfo_ismapped():
            self.redraw_callback()

    def prepare_figure(self):
        """Очищает рисунок, красит фон в цвет текущей темы и задаёт поля."""
        palette = theme.get_palette()
        self.figure.clear()
        self.figure.set_facecolor(palette["bg"])
        self.canvas_widget.configure(bg=palette["bg"])
        self.figure.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.07, wspace=0.08)
        return palette

    def new_axes(self):
        """Один набор осей на весь рисунок."""
        palette = self.prepare_figure()
        axes = self.figure.add_subplot(1, 1, 1)
        axes.set_facecolor(palette["bg"])
        return axes

    def new_axes_row(self, count):
        """Несколько наборов осей в одну строку."""
        palette = self.prepare_figure()
        axes_list = []
        for i in range(count):
            axes = self.figure.add_subplot(1, count, i + 1)
            axes.set_facecolor(palette["bg"])
            axes_list.append(axes)
        return axes_list

    def refresh_drawing(self):
        """Обновляет рисунок схемы или графа."""
        self.canvas.draw_idle()

    def refresh_chart(self):
        """Обновляет график с осями и подписями."""
        try:
            self.figure.tight_layout(pad=1.2)
        except ValueError:
            pass
        self.canvas.draw_idle()
