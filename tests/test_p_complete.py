"""Тесты алгоритмов для P-полных задач (папка core/p_complete)."""

import unittest

from core.structures.graph import parse_graph
from core.structures.circuit import parse_circuit
from core.structures.horn_formula import parse_horn_formula
from core.structures.grammar import parse_grammar_input
from core.p_complete.circuit_value import compute_gate, evaluate_circuit
from core.p_complete.horn_sat import solve_horn_sat, check_model
from core.p_complete.lfmis import lexicographically_first_mis, is_maximal_independent_set
from core.p_complete.lex_dfs import lexicographic_dfs, visited_before
from core.p_complete.max_flow import edmonds_karp
from core.p_complete.cyk import cyk
from core.analysis.generators import (generate_horn_formula, generate_connected_graph,
                                      generate_flow_network, make_example_grammar, generate_word)


def horn_brute_force(formula):
    """Эталон: перебор всех наборов значений переменных хорновской формулы."""
    variables = formula.variables
    count = len(variables)
    for mask in range(2 ** count):
        true_variables = []
        for i in range(count):
            if (mask // (2 ** i)) % 2 == 1:
                true_variables.append(variables[i])
        if check_model(formula, true_variables):
            return True
    return False


def word_in_language_brute_force(grammar, symbol, word):
    """Эталон для CYK: рекурсивная проверка выводимости слова из символа."""
    if len(word) == 1:
        for rule in grammar.terminal_rules:
            if rule[0] == symbol and rule[1] == word[0]:
                return True
        return False
    for rule in grammar.binary_rules:
        if rule[0] != symbol:
            continue
        for split in range(1, len(word)):
            left = word[0:split]
            right = word[split:len(word)]
            if word_in_language_brute_force(grammar, rule[1], left):
                if word_in_language_brute_force(grammar, rule[2], right):
                    return True
    return False


class CircuitValueTests(unittest.TestCase):

    def test_gate_truth_tables(self):
        self.assertEqual(compute_gate("NOT", [0]), 1)
        self.assertEqual(compute_gate("NOT", [1]), 0)
        for a in range(2):
            for b in range(2):
                self.assertEqual(compute_gate("AND", [a, b]), min(a, b))
                self.assertEqual(compute_gate("OR", [a, b]), max(a, b))
                self.assertEqual(compute_gate("NAND", [a, b]), 1 - min(a, b))
                self.assertEqual(compute_gate("NOR", [a, b]), 1 - max(a, b))

    def test_xor_circuit(self):
        for a in range(2):
            for b in range(2):
                text = ("a = " + str(a) + "\nb = " + str(b) + "\n"
                        "na = NOT a\nnb = NOT b\n"
                        "l = AND a nb\nr = AND na b\nx = OR l r")
                result = evaluate_circuit(parse_circuit(text))
                self.assertEqual(result.answer, (a + b) % 2)

    def test_steps_and_values(self):
        circuit = parse_circuit("x = 1\ny = 0\ng = OR x y\nh = NOT g")
        result = evaluate_circuit(circuit)
        self.assertEqual(result.details["values"], [1, 0, 1, 0])
        self.assertTrue(result.get_step_count() > 0)
        self.assertEqual(evaluate_circuit(circuit, False).get_step_count(), 0)


class HornSatTests(unittest.TestCase):

    def test_satisfiable(self):
        formula = parse_horn_formula("-> a\na -> b\na, b -> c\nd -> e\ne ->")
        result = solve_horn_sat(formula)
        self.assertTrue(result.answer)
        self.assertEqual(result.details["model"], ["a", "b", "c"])
        self.assertTrue(check_model(formula, result.details["model"]))

    def test_unsatisfiable(self):
        formula = parse_horn_formula("-> a\na -> b\na, b ->")
        result = solve_horn_sat(formula)
        self.assertFalse(result.answer)
        self.assertEqual(result.details["conflict_clause"], 2)

    def test_random_against_brute_force(self):
        for seed in range(60):
            formula = generate_horn_formula(7, 12, seed)
            result = solve_horn_sat(formula, False)
            self.assertEqual(result.answer, horn_brute_force(formula))
            if result.answer:
                self.assertTrue(check_model(formula, result.details["model"]))


class LfmisTests(unittest.TestCase):

    def test_path(self):
        graph, parameters = parse_graph("0 1\n1 2\n2 3\n3 4")
        self.assertEqual(lexicographically_first_mis(graph).answer, [0, 2, 4])

    def test_order_matters(self):
        graph, parameters = parse_graph("0 1\n0 2\n0 3")
        self.assertEqual(lexicographically_first_mis(graph).answer, [0])
        graph, parameters = parse_graph("3 0\n3 1\n3 2")
        self.assertEqual(lexicographically_first_mis(graph).answer, [0, 1, 2])

    def test_random_graphs_give_maximal_sets(self):
        for seed in range(30):
            graph = generate_connected_graph(15, 15, 1, seed)
            answer = lexicographically_first_mis(graph, False).answer
            self.assertTrue(is_maximal_independent_set(graph, answer))
            self.assertEqual(answer[0], 0)


class LexDfsTests(unittest.TestCase):

    def test_order(self):
        graph, parameters = parse_graph("0 3\n0 1\n1 4\n3 2\n2 4")
        result = lexicographic_dfs(graph, 0)
        self.assertEqual(result.details["order"], [0, 1, 4, 2, 3])
        self.assertTrue(visited_before(result.details["order"], 2, 3))
        self.assertFalse(visited_before(result.details["order"], 3, 1))

    def test_unreachable_vertices_not_visited(self):
        graph, parameters = parse_graph("0 1\n2 3")
        self.assertEqual(lexicographic_dfs(graph, 0).details["order"], [0, 1])


class MaxFlowTests(unittest.TestCase):

    def test_clrs_network(self):
        text = ("directed = yes\nsource = 0\nsink = 5\n"
                "0 1 16\n0 2 13\n1 2 10\n2 1 4\n1 3 12\n3 2 9\n2 4 14\n4 3 7\n3 5 20\n4 5 4")
        graph, parameters = parse_graph(text)
        result = edmonds_karp(graph, 0, 5)
        self.assertEqual(result.answer, 23)

    def test_max_flow_equals_min_cut(self):
        for seed in range(15):
            network = generate_flow_network(10, 20, seed)
            result = edmonds_karp(network, 0, network.vertex_count - 1, False)
            cut_capacity = 0
            reachable = result.details["reachable"]
            for edge in network.edges:
                if reachable[edge[0]] and not reachable[edge[1]]:
                    cut_capacity = cut_capacity + edge[2]
            self.assertEqual(result.answer, cut_capacity)

    def test_errors(self):
        graph, parameters = parse_graph("0 1 5")
        with self.assertRaises(ValueError):
            edmonds_karp(graph, 0, 1)
        graph, parameters = parse_graph("directed = yes\n0 1 5")
        with self.assertRaises(ValueError):
            edmonds_karp(graph, 0, 0)


class CykTests(unittest.TestCase):

    def test_classic_example(self):
        grammar = make_example_grammar()
        self.assertTrue(cyk(grammar, ["b", "a", "a", "b", "a"]).answer)
        self.assertFalse(cyk(grammar, ["a", "b", "b", "b"]).answer)

    def test_anbn(self):
        grammar, word = parse_grammar_input("S -> A T | A B\nT -> S B\nA -> a\nB -> b\nword = aabb")
        self.assertTrue(cyk(grammar, word).answer)
        self.assertFalse(cyk(grammar, ["a", "a", "b"]).answer)
        self.assertFalse(cyk(grammar, ["b", "a"]).answer)

    def test_random_words_against_brute_force(self):
        grammar = make_example_grammar()
        for seed in range(40):
            word = generate_word(1 + seed % 6, ["a", "b"], seed)
            expected = word_in_language_brute_force(grammar, "S", word)
            self.assertEqual(cyk(grammar, word, False).answer, expected)

    def test_empty_word(self):
        with self.assertRaises(ValueError):
            cyk(make_example_grammar(), [])


if __name__ == "__main__":
    unittest.main()
