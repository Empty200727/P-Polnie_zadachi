"""Страница «HORN-SAT»."""

from app.pages.algorithm_page import AlgorithmPage, BADGE_P_COMPLETE, BADGE_COMPLEXITY
from app import theme
from core.structures.horn_formula import parse_horn_formula, horn_formula_to_text
from core.p_complete.horn_sat import solve_horn_sat
from core.analysis.generators import generate_horn_formula
from visualization.p_complete_scenes import draw_horn_step


class HornSatPage(AlgorithmPage):

    def __init__(self, master, app):
        self.formula = None
        super().__init__(master, app)

    def get_title(self):
        return "HORN-SAT"

    def get_subtitle(self):
        return "Выполнимость хорновской формулы - алгоритм пометок (прямой логический вывод)"

    def get_badges(self):
        return [("P-полная", BADGE_P_COMPLETE), ("O(N)", BADGE_COMPLEXITY)]

    def get_examples_folder(self):
        return "horn_sat"

    def get_input_hint(self):
        return "Один дизъюнкт в строке: «a, b -> c» (правило), «-> a» (факт), «a, b ->» (цель: a и b не могут быть истинны одновременно)."

    def get_info_text(self):
        return ("В хорновском дизъюнкте не больше одного положительного литерала. "
                "Алгоритм выводит истинные переменные из фактов по правилам; если "
                "выводятся все посылки цели - противоречие. К HORN-SAT сводится "
                "монотонная CVP (см. страницу «Сведения»), поэтому задача P-полна.")

    def generate_random_text(self, seed):
        formula = generate_horn_formula(6, 9, seed)
        return horn_formula_to_text(formula)

    def solve(self, text):
        formula = parse_horn_formula(text)
        result = solve_horn_sat(formula)
        self.formula = formula
        return result

    def draw_step(self, axes, palette, step):
        draw_horn_step(axes, self.formula, step.state, self.result.details["conflict_clause"], palette)

    def get_stats(self, result):
        if result.answer:
            answer = "Выполнима"
            color = theme.SUCCESS
        else:
            answer = "Невыполнима"
            color = theme.DANGER
        return [
            ("Ответ", answer, color),
            ("Истинных переменных", str(len(result.details["model"])), theme.ACCENT),
            ("Дизъюнктов / переменных", str(self.formula.get_clause_count()) + " / " + str(len(self.formula.variables)), None),
            ("Операций", str(result.operations), None),
        ]
