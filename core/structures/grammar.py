"""
Контекстно-свободная грамматика в нормальной форме Хомского (НФХ).

В НФХ правила имеют только два вида:
    A -> B C     (два нетерминала)
    A -> a       (один терминал)

Текстовый формат (вход задачи «принадлежность слова КС-языку»):
    S -> A B | B C
    A -> B A | a
    word = baaba
Нетерминалы начинаются с заглавной буквы, терминалы - со строчной
буквы или являются другими символами. Стартовый символ - левая часть
первого правила.
"""

from core.text_format import clean_lines, split_parameters


class Grammar:
    """КС-грамматика в нормальной форме Хомского."""

    def __init__(self):
        self.start_symbol = None
        self.nonterminals = []
        self.terminals = []
        self.terminal_rules = []  # пары (A, a)
        self.binary_rules = []    # тройки (A, B, C)

    def add_nonterminal(self, symbol):
        if self.start_symbol is None:
            self.start_symbol = symbol
        if symbol not in self.nonterminals:
            self.nonterminals.append(symbol)

    def add_terminal_rule(self, left, terminal):
        self.add_nonterminal(left)
        if terminal not in self.terminals:
            self.terminals.append(terminal)
        self.terminal_rules.append((left, terminal))

    def add_binary_rule(self, left, first, second):
        self.add_nonterminal(left)
        self.add_nonterminal(first)
        self.add_nonterminal(second)
        self.binary_rules.append((left, first, second))

    def get_rule_count(self):
        return len(self.terminal_rules) + len(self.binary_rules)

    def to_text(self):
        """Текст грамматики: правила с одинаковой левой частью объединяются через |."""
        lines = []
        for symbol in self.nonterminals:
            alternatives = []
            for rule in self.binary_rules:
                if rule[0] == symbol:
                    alternatives.append(rule[1] + " " + rule[2])
            for rule in self.terminal_rules:
                if rule[0] == symbol:
                    alternatives.append(rule[1])
            if len(alternatives) > 0:
                lines.append(symbol + " -> " + " | ".join(alternatives))
        return "\n".join(lines)


def is_nonterminal(token):
    return len(token) > 0 and token[0].isupper()


def split_word(word_text):
    """Слово 'baaba' -> ['b','a','a','b','a']; слово 'id + id' -> ['id','+','id']."""
    word_text = word_text.strip()
    if " " in word_text:
        return word_text.split()
    symbols = []
    for symbol in word_text:
        symbols.append(symbol)
    return symbols


def parse_grammar_input(text):
    """
    Разбирает грамматику и слово. Возвращает пару (грамматика, слово),
    где слово - список терминалов.
    """
    lines = clean_lines(text)
    rule_lines, parameters = split_parameters(lines)
    grammar = Grammar()

    for line in rule_lines:
        if "->" not in line:
            raise ValueError("Правило должно содержать '->': " + line)
        parts = line.split("->")
        if len(parts) != 2:
            raise ValueError("В правиле должна быть ровно одна стрелка: " + line)
        left = parts[0].strip()
        if not is_nonterminal(left) or " " in left:
            raise ValueError("Левая часть правила должна быть одним нетерминалом: " + line)

        for alternative in parts[1].split("|"):
            tokens = alternative.split()
            if len(tokens) == 1 and not is_nonterminal(tokens[0]):
                grammar.add_terminal_rule(left, tokens[0])
            elif len(tokens) == 2 and is_nonterminal(tokens[0]) and is_nonterminal(tokens[1]):
                grammar.add_binary_rule(left, tokens[0], tokens[1])
            else:
                raise ValueError("Правило не в нормальной форме Хомского (нужно 'A -> B C' или 'A -> a'): " + line)

    if grammar.get_rule_count() == 0:
        raise ValueError("Грамматика не содержит правил")

    word = []
    if "word" in parameters:
        word = split_word(parameters["word"])
    if len(word) == 0:
        raise ValueError("Задайте слово для проверки строкой 'word = ...'")
    return grammar, word
