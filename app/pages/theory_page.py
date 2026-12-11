"""
Страница «Теория»: классы P и NC, P-полнота, теорема Ладнера, каталог задач.
Тексты разделов хранятся в app/content/theory_text.py.
"""

import customtkinter as ctk

from app import theme
from app.pages.base_page import BasePage
from app.widgets.page_header import PageHeader
from app.widgets.rich_text import RichTextView
from app.widgets.plot_view import PlotView
from app.widgets.data_table import DataTable
from app.pages.algorithm_page import BADGE_P, BADGE_P_COMPLETE
from app.content import theory_text
from visualization.charts import draw_growth_comparison, draw_complexity_classes

SECTION_P = "Класс P"
SECTION_NC = "Класс NC"
SECTION_COMPLETENESS = "P-полнота"
SECTION_LADNER = "Теорема Ладнера"
SECTION_CATALOG = "Каталог задач"


class TheoryPage(BasePage):

    def __init__(self, master, app):
        super().__init__(master, app)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = PageHeader(self, "Теоретические сведения",
                            "Основные определения и теоремы: классы P и NC, сводимость, P-полнота",
                            [("P", BADGE_P), ("P-полнота", BADGE_P_COMPLETE)])
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 10))

        self.selector = ctk.CTkSegmentedButton(self, values=[SECTION_P, SECTION_NC, SECTION_COMPLETENESS,
                                                             SECTION_LADNER, SECTION_CATALOG],
                                               font=theme.make_font(13), command=self.show_section,
                                               selected_color=theme.ACCENT, selected_hover_color=theme.ACCENT_HOVER)
        self.selector.grid(row=1, column=0, sticky="w", padx=24, pady=(0, 10))

        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        self.body.grid_columnconfigure(0, weight=3)
        self.body.grid_columnconfigure(1, weight=2)
        self.body.grid_rowconfigure(0, weight=1)

        self.text_view = RichTextView(self.body)
        self.plot = PlotView(self.body)
        self.plot.set_redraw_callback(self.draw_plot)
        self.catalog = DataTable(self.body, theory_text.CATALOG_COLUMNS, theory_text.CATALOG_WIDTHS)
        self.catalog.set_rows(theory_text.CATALOG_ROWS)

        self.current_section = SECTION_P
        self.selector.set(SECTION_P)
        self.show_section(SECTION_P)

    def show_section(self, name):
        self.current_section = name
        self.text_view.grid_forget()
        self.plot.grid_forget()
        self.catalog.grid_forget()

        if name == SECTION_CATALOG:
            self.catalog.grid(row=0, column=0, columnspan=2, sticky="nsew")
            return

        if name == SECTION_P:
            self.text_view.set_blocks(theory_text.CLASS_P)
        elif name == SECTION_NC:
            self.text_view.set_blocks(theory_text.CLASS_NC)
        elif name == SECTION_COMPLETENESS:
            self.text_view.set_blocks(theory_text.P_COMPLETENESS)
        else:
            self.text_view.set_blocks(theory_text.LADNER_THEOREM)

        if name == SECTION_LADNER:
            self.text_view.grid(row=0, column=0, columnspan=2, sticky="nsew")
        else:
            self.text_view.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
            self.plot.grid(row=0, column=1, sticky="nsew")
            self.draw_plot()

    def draw_plot(self):
        palette = theme.get_palette()
        axes = self.plot.new_axes()
        if self.current_section == SECTION_P:
            draw_growth_comparison(axes, palette)
            self.plot.refresh_chart()
        else:
            draw_complexity_classes(axes, palette)
            axes.set_title("Вложенность классов", color=palette["text"], fontsize=12, fontweight="bold")
            self.plot.refresh_drawing()

    def redraw(self):
        self.text_view.apply_theme()
        if self.current_section != SECTION_CATALOG and self.current_section != SECTION_LADNER:
            self.draw_plot()
