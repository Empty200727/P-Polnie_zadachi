"""
Хорновская формула - вход задачи HORN-SAT.

Хорновский дизъюнкт содержит не более одного положительного литерала.
Его удобно записывать как импликацию:
    (¬a ∨ ¬b ∨ c)   ->   a, b -> c      правило
    (a)             ->   -> a           факт
    (¬a ∨ ¬b)       ->   a, b ->        цель (заключение - «ложь»)

Текстовый формат: по одному дизъюнкту в строке, посылки через запятую
или пробел, затем '->' и одна переменная-заключение (или ничего).
"""

from core.text_format import clean_lines


class HornClause:
    """Хорновский дизъюнкт: посылки -> заключение."""

    def __init__(self, body, head):
        self.body = body  # список переменных-посылок
        self.head = head  # переменная-заключение или None

    def is_fact(self):
        return len(self.body) == 0 and self.head is not None

    def is_goal(self):
        return self.head is None

    def to_implication_text(self):
        """Запись в виде импликации: a ∧ b → c."""
        if len(self.body) == 0:
            left = "1"
        else:
            left = " ∧ ".join(self.body)
        if self.head is None:
            right = "0"
        else:
            right = self.head
        return left + " → " + right

    def to_cnf_text(self):
        """Запись в виде дизъюнкта: (¬a ∨ ¬b ∨ c)."""
        literals = []
        for variable in self.body:
            literals.append("¬" + variable)
        if self.head is not None:
            literals.append(self.head)
        if len(literals) == 0:
            return "( )"
        return "(" + " ∨ ".join(literals) + ")"

    def to_input_text(self):
        """Запись в текстовом формате ввода."""
        right = ""
        if self.head is not None:
            right = " " + self.head
        if len(self.body) == 0:
            return "->" + right
        return ", ".join(self.body) + " ->" + right


class HornFormula:
    """Конъюнкция хорновских дизъюнктов."""

    def __init__(self):
        self.clauses = []
        self.variables = []
        # Множество для быстрой проверки, встречалась ли переменная
        self.variable_set = set()

    def add_variable(self, name):
        if name not in self.variable_set:
            self.variable_set.add(name)
            self.variables.append(name)

    def add_clause(self, body, head):
        """Добавляет дизъюнкт. Повторяющиеся посылки удаляются."""
        unique_body = []
        for variable in body:
            if variable not in unique_body:
                unique_body.append(variable)
            self.add_variable(variable)
        if head is not None:
            self.add_variable(head)
        clause = HornClause(unique_body, head)
        self.clauses.append(clause)
        return clause

    def get_clause_count(self):
        return len(self.clauses)

    def get_length(self):
        """Длина формулы - общее число литералов."""
        length = 0
        for clause in self.clauses:
            length = length + len(clause.body)
            if clause.head is not None:
                length = length + 1
        return length

    def to_cnf_text(self):
        parts = []
        for clause in self.clauses:
            parts.append(clause.to_cnf_text())
        return " ∧ ".join(parts)


def check_variable_name(name, line):
    if name == "":
        raise ValueError("Пустое имя переменной в строке: " + line)
    for symbol in name:
        if symbol in "()[]{}<>=!":
            raise ValueError("Недопустимый символ '" + symbol + "' в имени переменной: " + line)


def parse_horn_formula(text):
    """Создаёт хорновскую формулу по тексту."""
    lines = clean_lines(text)
    formula = HornFormula()
    for line in lines:
        if "->" not in line:
            raise ValueError("Каждая строка должна содержать '->': " + line)
        parts = line.split("->")
        if len(parts) != 2:
            raise ValueError("В строке должна быть ровно одна стрелка '->': " + line)

        body = []
        for token in parts[0].replace(",", " ").split():
            check_variable_name(token, line)
            body.append(token)

        head_tokens = parts[1].replace(",", " ").split()
        if len(head_tokens) > 1:
            raise ValueError("В хорновском дизъюнкте не больше одного заключения: " + line)
        head = None
        if len(head_tokens) == 1:
            check_variable_name(head_tokens[0], line)
            head = head_tokens[0]

        if len(body) == 0 and head is None:
            raise ValueError("Пустой дизъюнкт: " + line)
        formula.add_clause(body, head)

    if formula.get_clause_count() == 0:
        raise ValueError("Формула пуста")
    return formula


def horn_formula_to_text(formula):
    lines = []
    for clause in formula.clauses:
        lines.append(clause.to_input_text())
    return "\n".join(lines)
