"""
Страница «Сведения между P-полными задачами».

Пользователь вводит схему и выбирает цепочку сведений:
    CVP → монотонная CVP → HORN-SAT
    CVP → NOR-CVP → LFMIS
Программа выполняет преобразования, решает каждую задачу и проверяет,
что ответы совпадают.
"""

import customtkinter as ctk

from app import theme
from app.pages.base_page import BasePage
from app.pages.algorithm_page import BADGE_P_COMPLETE, BADGE_COMPLEXITY
from app.widgets.page_header import PageHeader
from app.widgets.input_editor import InputEditor
from app.widgets.plot_view import PlotView
from app.widgets.log_view import LogView
from app.widgets.stat_tile import StatTile
from app.widgets.dialogs import show_error
from core.structures.circuit import parse_circuit, circuit_to_text
from core.p_complete.circuit_value import evaluate_circuit
from core.reductions.reduction_chain import run_horn_chain, run_lfmis_chain, check_reductions_on_random_circuits
from core.analysis.generators import generate_random_circuit
from visualization.graph_drawer import draw_message
from visualization.reduction_scenes import draw_evaluated_circuit, draw_horn_result, draw_lfmis_reduction

CHAIN_HORN = "CVP → MCVP → HORN-SAT"
CHAIN_LFMIS = "CVP → NOR-CVP → LFMIS"
STAGE_NAMES_HORN = ["1. Исходная схема", "2. Монотонная схема", "3. Формула HORN-SAT"]
STAGE_NAMES_LFMIS = ["1. Исходная схема", "2. Схема из NOR", "3. Граф LFMIS"]


class ReductionsPage(BasePage):

    def __init__(self, master, app):
        super().__init__(master, app)
        self.circuit = None
        self.chain_data = None
        self.random_seed = 0

        self.grid_columnconfigure(0, weight=0, minsize=350)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = PageHeader(self, "Сведения между P-полными задачами",
                            "Сведение на логарифмической памяти переводит вход одной задачи во вход другой с тем же ответом",
                            [("≤ʟ", BADGE_P_COMPLETE), ("размер O(n)", BADGE_COMPLEXITY)])
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(18, 10))

        self.build_left_panel()
        self.build_right_panel()
        self.run_reduction(False)

    def build_left_panel(self):
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=1, column=0, sticky="nsew", padx=(24, 12), pady=(0, 20))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(0, weight=1)

        self.editor = InputEditor(left, "Исходная схема (CVP)", "circuits",
                                  "Формат как на странице CVP: «x1 = 1», «g1 = AND x1 x2», «g2 = NOT g1».",
                                  self.handle_random)
        self.editor.grid(row=0, column=0, sticky="nsew")

        self.chain_selector = ctk.CTkSegmentedButton(left, values=[CHAIN_HORN, CHAIN_LFMIS],
                                                     font=theme.make_font(12), command=self.handle_chain_change,
                                                     selected_color=theme.ACCENT, selected_hover_color=theme.ACCENT_HOVER)
        self.chain_selector.set(CHAIN_HORN)
        self.chain_selector.grid(row=1, column=0, sticky="ew", pady=(10, 6))

        run_button = ctk.CTkButton(left, text="Выполнить сведение", height=40, corner_radius=10,
                                   font=theme.make_font(15, True), fg_color=theme.ACCENT,
                                   hover_color=theme.ACCENT_HOVER, command=self.handle_run)
        run_button.grid(row=2, column=0, sticky="ew", pady=(4, 8))

        tiles_frame = ctk.CTkFrame(left, fg_color="transparent")
        tiles_frame.grid(row=3, column=0, sticky="ew")
        tiles_frame.grid_columnconfigure(0, weight=1, uniform="tiles")
        tiles_frame.grid_columnconfigure(1, weight=1, uniform="tiles")
        self.tiles = []
        titles = ["Значение CVP", "После шага 1", "Ответ итоговой задачи", "Ответы совпадают"]
        for i in range(4):
            tile = StatTile(tiles_frame, titles[i])
            tile.grid(row=i // 2, column=i % 2, sticky="ew", padx=3, pady=3)
            self.tiles.append(tile)

        check_button = ctk.CTkButton(left, text="Проверить на 300 случайных схемах", height=32,
                                     font=theme.make_font(12), fg_color=theme.ACCENT_SOFT, text_color=theme.ACCENT,
                                     hover_color=theme.NAV_HOVER, command=self.handle_random_check)
        check_button.grid(row=4, column=0, sticky="ew", pady=(8, 2))
        self.check_label = ctk.CTkLabel(left, text="Обе цепочки сведений проверяются на случайных схемах",
                                        font=theme.make_font(11), text_color=theme.TEXT_MUTED,
                                        wraplength=320, justify="left")
        self.check_label.grid(row=5, column=0, sticky="ew")

    def build_right_panel(self):
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.grid(row=1, column=1, sticky="nsew", padx=(0, 24), pady=(0, 20))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        self.stage_selector = ctk.CTkSegmentedButton(right, values=STAGE_NAMES_HORN, font=theme.make_font(13),
                                                     command=self.handle_stage_change,
                                                     selected_color=theme.ACCENT, selected_hover_color=theme.ACCENT_HOVER)
        self.stage_selector.set(STAGE_NAMES_HORN[1])
        self.stage_selector.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.plot = PlotView(right)
        self.plot.grid(row=1, column=0, sticky="nsew")
        self.plot.set_redraw_callback(self.redraw)

        self.log = LogView(right, "Правила преобразования", None)
        self.log.configure(height=170)
        self.log.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        self.log.grid_propagate(False)

    # ----- Обработчики -----

    def handle_random(self):
        self.random_seed = self.random_seed + 1
        return circuit_to_text(generate_random_circuit(3, 6, self.random_seed))

    def handle_chain_change(self, value):
        if value == CHAIN_HORN:
            names = STAGE_NAMES_HORN
        else:
            names = STAGE_NAMES_LFMIS
        self.stage_selector.configure(values=names)
        self.stage_selector.set(names[1])
        self.run_reduction(False)

    def handle_stage_change(self, value):
        self.redraw()

    def handle_run(self):
        self.run_reduction(True)

    def handle_random_check(self):
        self.check_label.configure(text="Проверка выполняется…")
        self.update_idletasks()
        matches, total = check_reductions_on_random_circuits(300, 4, 12, 1000)
        if matches == total:
            text = "Совпало " + str(matches) + " из " + str(total) + ": обе цепочки дали тот же ответ, что и прямое вычисление схемы"
            color = theme.SUCCESS
        else:
            text = "Совпало " + str(matches) + " из " + str(total) + " - есть расхождения!"
            color = theme.DANGER
        self.check_label.configure(text=text, text_color=color)

    def run_reduction(self, show_errors):
        try:
            circuit = parse_circuit(self.editor.get_text())
            if circuit.get_size() > 30:
                raise ValueError("Для наглядности используйте схему не больше 30 гейтов")
            if self.chain_selector.get() == CHAIN_HORN:
                data = run_horn_chain(circuit)
            else:
                data = run_lfmis_chain(circuit)
        except ValueError as error:
            if show_errors:
                show_error(str(error))
            return
        self.circuit = circuit
        self.chain_data = data
        self.update_tiles()
        self.redraw()

    def update_tiles(self):
        data = self.chain_data
        if self.chain_selector.get() == CHAIN_HORN:
            middle_title = "Монотонная схема"
            middle_value = data["monotone_value"]
            final_title = "HORN-SAT"
            if data["horn_result"].answer:
                final_text = "выполнима ⇒ 0"
            else:
                final_text = "невыполнима ⇒ 1"
        else:
            middle_title = "NOR-схема"
            middle_value = data["nor_value"]
            final_title = "LFMIS"
            if data["lfmis_value"] == 1:
                final_text = "выход ∈ LFMIS ⇒ 1"
            else:
                final_text = "выход ∉ LFMIS ⇒ 0"
        self.tiles[0].set_value(str(data["original_value"]), theme.ACCENT)
        self.tiles[1].set_title(middle_title)
        self.tiles[1].set_value(str(middle_value), theme.ACCENT)
        self.tiles[2].set_title(final_title)
        self.tiles[2].set_value(final_text, theme.ACCENT)
        if data["all_equal"]:
            self.tiles[3].set_value("Да ✓", theme.SUCCESS)
        else:
            self.tiles[3].set_value("Нет ✗", theme.DANGER)

    def get_stage_index(self):
        value = self.stage_selector.get()
        names = STAGE_NAMES_HORN
        if self.chain_selector.get() == CHAIN_LFMIS:
            names = STAGE_NAMES_LFMIS
        for i in range(len(names)):
            if names[i] == value:
                return i
        return 1

    def redraw(self):
        axes = self.plot.new_axes()
        palette = theme.get_palette()
        if self.chain_data is None:
            draw_message(axes, "Введите схему и нажмите «Выполнить сведение»", palette)
            self.plot.refresh_drawing()
            return

        data = self.chain_data
        stage = self.get_stage_index()
        horn_chain = self.chain_selector.get() == CHAIN_HORN

        if stage == 0:
            values = evaluate_circuit(self.circuit, False).details["values"]
            draw_evaluated_circuit(axes, self.circuit, values, [], "Исходная схема: значение выхода = " +
                                   str(data["original_value"]), palette)
            self.log.set_text("Исходная схема содержит " + str(self.circuit.get_size()) + " гейтов, глубина " +
                              str(self.circuit.get_depth()) + ".\nВыберите шаг 2 или 3, чтобы увидеть преобразование.")
        elif stage == 1 and horn_chain:
            monotone = data["monotone"]["circuit"]
            values = evaluate_circuit(monotone, False).details["values"]
            draw_evaluated_circuit(axes, monotone, values, [], "Монотонная схема (" + str(monotone.get_size()) +
                                   " гейтов): значение = " + str(data["monotone_value"]), palette)
            self.log.set_lines(data["monotone"]["log"])
        elif stage == 1:
            nor_circuit = data["nor"]["circuit"]
            values = evaluate_circuit(nor_circuit, False).details["values"]
            draw_evaluated_circuit(axes, nor_circuit, values, [], "Схема из NOR (" + str(nor_circuit.get_size()) +
                                   " гейтов): значение = " + str(data["nor_value"]), palette)
            self.log.set_lines(data["nor"]["log"])
        elif horn_chain:
            formula = data["horn"]["formula"]
            if data["horn_result"].answer:
                verdict = "выполнима ⇒ выход схемы = 0"
            else:
                verdict = "невыполнима ⇒ выход схемы = 1"
            draw_horn_result(axes, formula, data["horn_result"], "HORN-SAT: формула " + verdict, palette)
            self.log.set_lines(data["horn"]["log"])
        else:
            draw_lfmis_reduction(axes, data["nor"]["circuit"], data["lfmis"], data["lfmis_result"],
                                 "Граф для LFMIS: значение выхода = " + str(data["lfmis_value"]), palette)
            self.log.set_lines(data["lfmis"]["log"])
        self.plot.refresh_drawing()
