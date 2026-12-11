"""Страница «Значение схемы (CVP)»."""

from app.pages.algorithm_page import AlgorithmPage, BADGE_P_COMPLETE, BADGE_COMPLEXITY
from app import theme
from core.structures.circuit import parse_circuit, circuit_to_text
from core.p_complete.circuit_value import evaluate_circuit
from core.analysis.generators import generate_random_circuit
from visualization.p_complete_scenes import draw_cvp_step


class CircuitValuePage(AlgorithmPage):

    def __init__(self, master, app):
        self.circuit = None
        super().__init__(master, app)

    def get_title(self):
        return "Значение схемы (CVP)"

    def get_subtitle(self):
        return "Circuit Value Problem - каноническая P-полная задача (теорема Ладнера, 1975)"

    def get_badges(self):
        return [("P-полная", BADGE_P_COMPLETE), ("O(n)", BADGE_COMPLEXITY)]

    def get_examples_folder(self):
        return "circuits"

    def get_input_hint(self):
        return "«x1 = 1» - вход; «g1 = AND x1 x2» - гейт (AND, OR, NOT, NOR, NAND). Гейт ссылается только на строки выше. «output = g1» - выход."

    def get_info_text(self):
        return ("Гейты вычисляются строго по порядку: каждый ждёт значения своих входов. "
                "Последовательно это O(n), но параллельно быстрее глубины схемы не получится. "
                "Работу любой полиномиальной машины Тьюринга можно записать такой схемой, "
                "поэтому к CVP сводится любая задача из P.")

    def generate_random_text(self, seed):
        circuit = generate_random_circuit(4, 8, seed)
        return circuit_to_text(circuit)

    def solve(self, text):
        circuit = parse_circuit(text)
        if circuit.get_size() > 70:
            raise ValueError("Для наглядного рисунка используйте схему не больше 70 гейтов")
        result = evaluate_circuit(circuit)
        self.circuit = circuit
        return result

    def draw_step(self, axes, palette, step):
        draw_cvp_step(axes, self.circuit, step.state, palette)

    def get_stats(self, result):
        if result.answer == 1:
            color = theme.SUCCESS
        else:
            color = theme.DANGER
        return [
            ("Значение выхода", str(result.answer), color),
            ("Гейтов", str(self.circuit.get_size()), None),
            ("Глубина схемы", str(self.circuit.get_depth()), theme.ACCENT),
            ("Операций", str(result.operations), None),
        ]
