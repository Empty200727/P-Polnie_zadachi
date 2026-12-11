"""
Главная страница: краткое описание темы, диаграмма классов сложности
и карточки для перехода к разделам программы.
"""

import customtkinter as ctk

from app import theme
from app.pages.base_page import BasePage
from app.widgets.plot_view import PlotView
from visualization.charts import draw_complexity_classes
from core.control_examples import get_control_examples

# Карточки разделов: (ключ страницы, значок, название, описание)
SECTIONS = [
    ("theory", "∑", "Теория", "Классы P и NC, сводимость на логарифмической памяти, P-полнота, теорема Ладнера."),
    ("dijkstra", "→", "Задачи класса P", "Дейкстра, Краскал и 2-SAT: классические полиномиальные алгоритмы."),
    ("cvp", "∧", "P-полные задачи", "CVP, HORN-SAT, LFMIS, лексикографический DFS, поток, CYK - с пошаговой анимацией."),
    ("reductions", "≤", "Сведения", "CVP → HORN-SAT и CVP → LFMIS: как одна P-полная задача переводится в другую."),
    ("parallel", "∥", "Параллелизм", "Почему P-полные задачи не ускоряются на многих процессорах: T_p ≥ глубина."),
    ("benchmark", "↗", "Анализ сложности", "Замеры времени и оценка степени полинома; сравнение с перебором 2ⁿ."),
]


class SectionCard(ctk.CTkFrame):
    """Карточка раздела. Щелчок по карточке открывает раздел."""

    def __init__(self, master, page_key, icon, title, description, on_open):
        super().__init__(master, fg_color=theme.CARD, corner_radius=14, border_width=1, border_color=theme.CARD_BORDER)
        self.page_key = page_key
        self.on_open = on_open
        self.grid_columnconfigure(1, weight=1)

        icon_label = ctk.CTkLabel(self, text=icon, width=44, height=44, corner_radius=12, fg_color=theme.ACCENT_SOFT,
                                  text_color=theme.ACCENT, font=theme.make_font(20, True))
        icon_label.grid(row=0, column=0, rowspan=2, padx=(14, 12), pady=12)
        title_label = ctk.CTkLabel(self, text=title, font=theme.make_font(15, True), text_color=theme.TEXT, anchor="w")
        title_label.grid(row=0, column=1, sticky="sew", pady=(10, 0))
        text_label = ctk.CTkLabel(self, text=description, font=theme.make_font(12), text_color=theme.TEXT_MUTED,
                                  anchor="w", justify="left", wraplength=300)
        text_label.grid(row=1, column=1, sticky="new", pady=(0, 10))
        open_button = ctk.CTkButton(self, text="→", width=36, height=36, corner_radius=10,
                                    font=theme.make_font(16, True), fg_color="transparent", text_color=theme.ACCENT,
                                    hover_color=theme.NAV_HOVER, command=self.open)
        open_button.grid(row=0, column=2, rowspan=2, padx=(6, 12))

        for widget in [self, icon_label, title_label, text_label]:
            widget.bind("<Button-1>", self.handle_click)

    def handle_click(self, event):
        self.open()

    def open(self):
        self.on_open(self.page_key)


class HomePage(BasePage):

    def __init__(self, master, app):
        super().__init__(master, app)
        self.grid_columnconfigure(0, weight=5)
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(1, weight=1)

        self.build_hero()

        self.plot = PlotView(self)
        self.plot.grid(row=1, column=0, sticky="nsew", padx=(24, 10), pady=(0, 20))
        self.plot.set_redraw_callback(self.redraw)

        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.grid(row=1, column=1, sticky="nsew", padx=(10, 24), pady=(0, 20))
        cards.grid_columnconfigure(0, weight=1)
        for i in range(len(SECTIONS)):
            section = SECTIONS[i]
            card = SectionCard(cards, section[0], section[1], section[2], section[3], self.app.show_page)
            card.grid(row=i, column=0, sticky="ew", pady=(0, 7))

    def build_hero(self):
        hero = ctk.CTkFrame(self, fg_color=theme.ACCENT, corner_radius=18)
        hero.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(20, 14))
        hero.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(hero, text="Решение задач класса P. P-полные задачи", font=theme.make_font(28, True),
                             text_color="#FFFFFF", anchor="w")
        title.grid(row=0, column=0, sticky="w", padx=28, pady=(22, 4))
        text = ("Класс P - задачи, решаемые за полиномиальное время. P-полные задачи - самые трудные из них: "
                "к ним сводится любая задача из P, и, скорее всего, их нельзя эффективно распараллелить. "
                "Программа решает такие задачи, показывает работу алгоритмов по шагам, "
                "выполняет сведения и измеряет сложность.")
        description = ctk.CTkLabel(hero, text=text, font=theme.make_font(14), text_color="#E9E6FF",
                                   anchor="w", justify="left", wraplength=1000)
        description.grid(row=1, column=0, sticky="w", padx=28, pady=(0, 12))

        facts = ctk.CTkFrame(hero, fg_color="transparent")
        facts.grid(row=2, column=0, sticky="w", padx=24, pady=(0, 20))
        example_count = len(get_control_examples())
        fact_texts = ["9 алгоритмов", "4 сведения", "моделирование NC", "контрольных примеров: " + str(example_count)]
        for fact in fact_texts:
            chip = ctk.CTkLabel(facts, text="   " + fact + "   ", font=theme.make_font(12, True), text_color="#FFFFFF",
                                fg_color=("#4A3BC4", "#6A5AE0"), corner_radius=12, height=28)
            chip.pack(side="left", padx=4)

    def redraw(self):
        axes = self.plot.new_axes()
        palette = theme.get_palette()
        draw_complexity_classes(axes, palette)
        axes.set_title("Иерархия классов сложности", color=palette["text"], fontsize=13, fontweight="bold")
        self.plot.refresh_drawing()
