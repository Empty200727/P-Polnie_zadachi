"""Страница «2-SAT (выполнимость 2-КНФ)»."""

from app.pages.algorithm_page import AlgorithmPage, BADGE_P, BADGE_COMPLEXITY
from app import theme
from core.structures.cnf_formula import parse_cnf_formula, cnf_formula_to_text
from core.p_class.two_sat import solve_2sat
from core.analysis.generators import generate_cnf_formula
from visualization.p_class_scenes import draw_two_sat_step


class TwoSatPage(AlgorithmPage):

    def __init__(self, master, app):
        self.formula = None
        super().__init__(master, app)

    def get_title(self):
        return "2-SAT"

    def get_subtitle(self):
        return "Выполнимость формулы в 2-КНФ через граф импликаций и компоненты сильной связности"

    def get_badges(self):
        return [("класс P", BADGE_P), ("O(n + m)", BADGE_COMPLEXITY)]

    def get_examples_folder(self):
        return "two_sat"

    def get_input_hint(self):
        return "Один дизъюнкт в строке, не больше двух литералов: «a | -b». Отрицание: -a, !a или ¬a."

    def get_info_text(self):
        return ("Дизъюнкт (a ∨ b) равносилен импликациям ¬a → b и ¬b → a. Формула "
                "невыполнима ⇔ x и ¬x лежат в одной компоненте сильной связности. "
                "2-SAT лежит в P, а 3-SAT уже NP-полна: так проходит граница между P и NP.")

    def generate_random_text(self, seed):
        formula = generate_cnf_formula(4, 6, 2, seed)
        return cnf_formula_to_text(formula)

    def solve(self, text):
        formula = parse_cnf_formula(text)
        if formula.get_variable_count() > 12:
            raise ValueError("Для наглядного рисунка используйте не больше 12 переменных")
        result = solve_2sat(formula)
        self.formula = formula
        return result

    def draw_step(self, axes, palette, step):
        draw_two_sat_step(axes, self.formula, step.state, palette)

    def get_stats(self, result):
        if result.answer:
            answer = "Выполнима"
            color = theme.SUCCESS
        else:
            answer = "Невыполнима"
            color = theme.DANGER
        component_count = 0
        for component in result.details["component"]:
            if component + 1 > component_count:
                component_count = component + 1
        return [
            ("Ответ", answer, color),
            ("Переменных / дизъюнктов", str(self.formula.get_variable_count()) + " / " + str(len(self.formula.clauses)), None),
            ("Компонент связности", str(component_count), theme.ACCENT),
            ("Операций", str(result.operations), None),
        ]
