"""
Принадлежность слова контекстно-свободному языку (алгоритм CYK).

Дано: КС-грамматика G в нормальной форме Хомского и слово w.
Вопрос: выводится ли w из стартового символа G?

Задача P-полна, если грамматика является частью входа
(Джонс и Ласер, 1976).

Алгоритм Кока - Янгера - Касами (CYK) - динамическое программирование:
table[length][start] - множество нетерминалов, из которых выводится
подслово длины length+1, начинающееся с позиции start.
Сложность - O(n^3 · |G|).
"""

from core.result import AlgorithmResult


def cyk(grammar, word, record_steps=True):
    result = AlgorithmResult("Алгоритм CYK")
    n = len(word)
    if n == 0:
        raise ValueError("Слово не должно быть пустым")

    table = []
    for length_index in range(n):
        row = []
        for start in range(n - length_index):
            row.append(set())
        table.append(row)

    # Подслова длины 1: правила A -> a
    for position in range(n):
        for rule in grammar.terminal_rules:
            result.add_operations(1)
            if rule[1] == word[position]:
                table[0][position].add(rule[0])
        if record_steps:
            result.add_step("Символ '" + word[position] + "' (позиция " + str(position + 1) + "): " + set_to_text(table[0][position]),
                            make_state(table, 0, position))

    # Подслова длины 2..n: правила A -> B C
    for length in range(2, n + 1):
        for start in range(0, n - length + 1):
            cell = table[length - 1][start]
            for split in range(1, length):
                left_cell = table[split - 1][start]
                right_cell = table[length - split - 1][start + split]
                for rule in grammar.binary_rules:
                    result.add_operations(1)
                    if rule[1] in left_cell and rule[2] in right_cell:
                        cell.add(rule[0])
            if record_steps:
                piece = "".join(word[start:start + length])
                result.add_step("Подслово '" + piece + "' (длина " + str(length) + "): " + set_to_text(cell),
                                make_state(table, length - 1, start))

    belongs = grammar.start_symbol in table[n - 1][0]
    if record_steps:
        if belongs:
            text = "Стартовый символ " + grammar.start_symbol + " есть в верхней ячейке - слово принадлежит языку"
        else:
            text = "Стартового символа " + grammar.start_symbol + " нет в верхней ячейке - слово не принадлежит языку"
        result.add_step(text, make_state(table, n - 1, 0))

    result.answer = belongs
    result.details["table"] = table
    return result


def set_to_text(symbols):
    if len(symbols) == 0:
        return "∅"
    return "{" + ", ".join(sorted(symbols)) + "}"


def make_state(table, length_index, start):
    copy = []
    for row in table:
        new_row = []
        for cell in row:
            new_row.append(set(cell))
        copy.append(new_row)
    return {"table": copy, "current": (length_index, start)}
