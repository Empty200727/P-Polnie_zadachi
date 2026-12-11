"""
Главное окно приложения: боковое меню слева, область страниц справа.

Страницы создаются при первом открытии (это ускоряет запуск программы)
и затем хранятся в словаре self.pages.
"""

import customtkinter as ctk

from app import theme
from app.widgets.nav_button import NavButton
from app.pages.home_page import HomePage
from app.pages.theory_page import TheoryPage
from app.pages.p_class.dijkstra_page import DijkstraPage
from app.pages.p_class.kruskal_page import KruskalPage
from app.pages.p_class.two_sat_page import TwoSatPage
from app.pages.p_complete.circuit_value_page import CircuitValuePage
from app.pages.p_complete.horn_sat_page import HornSatPage
from app.pages.p_complete.lfmis_page import LfmisPage
from app.pages.p_complete.lex_dfs_page import LexDfsPage
from app.pages.p_complete.max_flow_page import MaxFlowPage
from app.pages.p_complete.cyk_page import CykPage
from app.pages.reductions_page import ReductionsPage
from app.pages.parallel_page import ParallelPage
from app.pages.benchmark_page import BenchmarkPage
from app.pages.testing_page import TestingPage

APP_TITLE = "P-Lab - задачи класса P и P-полные задачи"


class MenuItem:
    """Пункт бокового меню."""

    def __init__(self, key, title, icon, page_class):
        self.key = key
        self.title = title
        self.icon = icon
        self.page_class = page_class


def get_menu_sections():
    """Разделы меню: список пар (название раздела, список пунктов)."""
    return [
        ("ОБЗОР", [
            MenuItem("home", "Главная", "★", HomePage),
            MenuItem("theory", "Теория", "∑", TheoryPage),
        ]),
        ("КЛАСС P", [
            MenuItem("dijkstra", "Кратчайшие пути", "→", DijkstraPage),
            MenuItem("kruskal", "Остовное дерево", "⋈", KruskalPage),
            MenuItem("two_sat", "2-SAT", "⇄", TwoSatPage),
        ]),
        ("P-ПОЛНЫЕ ЗАДАЧИ", [
            MenuItem("cvp", "Значение схемы (CVP)", "∧", CircuitValuePage),
            MenuItem("horn", "HORN-SAT", "⇒", HornSatPage),
            MenuItem("lfmis", "LFMIS", "○", LfmisPage),
            MenuItem("dfs", "Лексикографический DFS", "↳", LexDfsPage),
            MenuItem("flow", "Максимальный поток", "≈", MaxFlowPage),
            MenuItem("cyk", "КС-грамматики (CYK)", "G", CykPage),
        ]),
        ("ИССЛЕДОВАНИЕ", [
            MenuItem("reductions", "Сведения", "≤", ReductionsPage),
            MenuItem("parallel", "Параллелизм", "∥", ParallelPage),
            MenuItem("benchmark", "Анализ сложности", "↗", BenchmarkPage),
            MenuItem("testing", "Тестирование", "✓", TestingPage),
        ]),
    ]


class MainWindow(ctk.CTk):

    def __init__(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        super().__init__()
        theme.setup_fonts(self)

        self.title(APP_TITLE)
        self.geometry("1440x900")
        self.minsize(1240, 780)
        self.configure(fg_color=theme.BACKGROUND)

        self.menu_items = {}
        self.nav_buttons = {}
        self.pages = {}
        self.current_key = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_sidebar()
        self.content = ctk.CTkFrame(self, fg_color=theme.BACKGROUND, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.show_page("home")

    def build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=260, fg_color=theme.SIDEBAR, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsw")
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(1, weight=1)

        # Логотип
        logo = ctk.CTkFrame(sidebar, fg_color="transparent")
        logo.grid(row=0, column=0, sticky="ew", padx=18, pady=(20, 10))
        badge = ctk.CTkLabel(logo, text="P", width=40, height=40, corner_radius=10, fg_color=theme.ACCENT,
                             text_color="#FFFFFF", font=theme.make_font(22, True))
        badge.grid(row=0, column=0, rowspan=2, padx=(0, 10))
        name = ctk.CTkLabel(logo, text="P-Lab", font=theme.make_font(20, True), text_color=theme.TEXT, anchor="w")
        name.grid(row=0, column=1, sticky="w")
        caption = ctk.CTkLabel(logo, text="класс P и P-полнота", font=theme.make_font(11),
                               text_color=theme.TEXT_MUTED, anchor="w")
        caption.grid(row=1, column=1, sticky="w")

        # Пункты меню
        menu = ctk.CTkFrame(sidebar, fg_color="transparent")
        menu.grid(row=1, column=0, sticky="nsew", padx=10)
        menu.grid_columnconfigure(0, weight=1)
        row = 0
        for section in get_menu_sections():
            section_label = ctk.CTkLabel(menu, text=section[0], font=theme.make_font(11, True),
                                         text_color=theme.TEXT_MUTED, anchor="w")
            section_label.grid(row=row, column=0, sticky="ew", padx=10, pady=(10, 2))
            row = row + 1
            for item in section[1]:
                button = NavButton(menu, item.title, item.icon, item.key, self.show_page)
                button.grid(row=row, column=0, sticky="ew", pady=1)
                self.nav_buttons[item.key] = button
                self.menu_items[item.key] = item
                row = row + 1

        # Переключатель темы
        bottom = ctk.CTkFrame(sidebar, fg_color="transparent")
        bottom.grid(row=2, column=0, sticky="ew", padx=20, pady=(6, 18))
        self.theme_switch = ctk.CTkSwitch(bottom, text="Тёмная тема", font=theme.make_font(12),
                                          text_color=theme.TEXT, progress_color=theme.ACCENT,
                                          command=self.toggle_theme)
        self.theme_switch.select()
        self.theme_switch.pack(anchor="w")

    def show_page(self, key):
        """Открывает страницу по её ключу; при первом открытии создаёт её."""
        if key == self.current_key:
            return
        if self.current_key is not None:
            old_page = self.pages[self.current_key]
            old_page.on_hide()
            old_page.grid_forget()
            self.nav_buttons[self.current_key].set_active(False)

        if key not in self.pages:
            page_class = self.menu_items[key].page_class
            self.pages[key] = page_class(self.content, self)

        page = self.pages[key]
        page.grid(row=0, column=0, sticky="nsew")
        self.nav_buttons[key].set_active(True)
        self.current_key = key
        page.on_show()

    def toggle_theme(self):
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")
        # Рисунки matplotlib перерисовываются в цветах новой темы
        if self.current_key is not None:
            self.pages[self.current_key].redraw()

    def on_close(self):
        if self.current_key is not None:
            self.pages[self.current_key].on_hide()
        self.quit()
        self.destroy()
