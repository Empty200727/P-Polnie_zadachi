"""
Формула в конъюнктивной нормальной форме (КНФ) - вход задач 2-SAT и SAT.

Текстовый формат: один дизъюнкт в строке, литералы разделяются пробелом
или символом '|'. Отрицание обозначается знаком '-', '!' или '¬'.
    a | -b
    -a | c
    b c
"""

from core.text_format import clean_lines


class CnfFormula:
    """
    Формула в КНФ. Переменные нумеруются с 1. Литерал - целое число:
    +i означает переменную i, -i - её отрицание.
    """

    def __init__(self):
        self.variable_names = []   # имя переменной с номером i хранится в позиции i-1
        self.name_to_number = {}
        self.clauses = []          # список дизъюнктов, дизъюнкт - список литералов

    def get_variable_number(self, name):
        """Возвращает номер переменной, при необходимости добавляя её."""
        if name not in self.name_to_number:
            self.variable_names.append(name)
            self.name_to_number[name] = len(self.variable_names)
        return self.name_to_number[name]

    def add_clause(self, literals):
        self.clauses.append(literals)

    def get_variable_count(self):
        return len(self.variable_names)

    def get_variable_name(self, number):
        return self.variable_names[number - 1]

    def literal_to_text(self, literal):
        if literal > 0:
            return self.get_variable_name(literal)
        return "¬" + self.get_variable_name(-literal)

    def clause_to_text(self, clause):
        parts = []
        for literal in clause:
            parts.append(self.literal_to_text(literal))
        return "(" + " ∨ ".join(parts) + ")"

    def is_2cnf(self):
        for clause in self.clauses:
            if len(clause) > 2:
                return False
        return True


def parse_cnf_formula(text):
    """Создаёт формулу КНФ по тексту."""
    lines = clean_lines(text)
    formula = CnfFormula()
    for line in lines:
        prepared = line.replace("|", " ").replace("∨", " ").replace(",", " ")
        literals = []
        for token in prepared.split():
            negative = False
            name = token
            if token[0] == "-" or token[0] == "!" or token[0] == "¬":
                negative = True
                name = token[1:]
            if name == "":
                raise ValueError("Пустое имя переменной в строке: " + line)
            number = formula.get_variable_number(name)
            if negative:
                literals.append(-number)
            else:
                literals.append(number)
        if len(literals) == 0:
            raise ValueError("Пустой дизъюнкт в строке: " + line)
        formula.add_clause(literals)
    if len(formula.clauses) == 0:
        raise ValueError("Формула пуста")
    return formula


def cnf_formula_to_text(formula):
    lines = []
    for clause in formula.clauses:
        parts = []
        for literal in clause:
            if literal > 0:
                parts.append(formula.get_variable_name(literal))
            else:
                parts.append("-" + formula.get_variable_name(-literal))
        lines.append(" | ".join(parts))
    return "\n".join(lines)
