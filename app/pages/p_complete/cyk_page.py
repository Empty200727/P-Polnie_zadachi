"""Страница «Принадлежность слова КС-языку (алгоритм CYK)»."""

from app.pages.algorithm_page import AlgorithmPage, BADGE_P_COMPLETE, BADGE_COMPLEXITY
from app import theme
from core.structures.grammar import parse_grammar_input
from core.p_complete.cyk import cyk
from core.analysis.generators import make_example_grammar, generate_word
from visualization.p_complete_scenes import draw_cyk_step


class CykPage(AlgorithmPage):

    def __init__(self, master, app):
        self.grammar = None
        self.word = None
        super().__init__(master, app)

    def get_title(self):
        return "КС-грамматики (CYK)"

    def get_subtitle(self):
        return "Выводится ли слово из контекстно-свободной грамматики - алгоритм Кока - Янгера - Касами"

    def get_badges(self):
        return [("P-полная", BADGE_P_COMPLETE), ("O(n³·|G|)", BADGE_COMPLEXITY)]

    def get_examples_folder(self):
        return "cyk"

    def get_input_hint(self):
        return "Правила в нормальной форме Хомского: «S -> A B | B C», «A -> a». Нетерминалы - с заглавной буквы. Слово: word = baaba."

    def get_info_text(self):
        return ("Динамическое программирование: ячейка таблицы хранит нетерминалы, "
                "из которых выводится подслово. Если грамматика - часть входа, задача "
                "P-полна (Джонс, Ласер, 1976). Для фиксированной грамматики она лежит в NC.")

    def generate_random_text(self, seed):
        grammar = make_example_grammar()
        word = generate_word(5, ["a", "b"], seed)
        return grammar.to_text() + "\nword = " + "".join(word)

    def solve(self, text):
        grammar, word = parse_grammar_input(text)
        if len(word) > 14:
            raise ValueError("Для наглядной таблицы используйте слово не длиннее 14 символов")
        result = cyk(grammar, word)
        self.grammar = grammar
        self.word = word
        return result

    def draw_step(self, axes, palette, step):
        draw_cyk_step(axes, self.grammar, self.word, step.state, palette)

    def get_stats(self, result):
        if result.answer:
            answer = "Принадлежит"
            color = theme.SUCCESS
        else:
            answer = "Не принадлежит"
            color = theme.DANGER
        return [
            ("Ответ", answer, color),
            ("Длина слова", str(len(self.word)), theme.ACCENT),
            ("Правил грамматики", str(self.grammar.get_rule_count()), None),
            ("Операций", str(result.operations), None),
        ]
