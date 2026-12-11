"""Тесты разбора входных данных (папка core/structures)."""

import unittest

from core.structures.graph import parse_graph, graph_to_text
from core.structures.circuit import parse_circuit, circuit_to_text, GATE_AND
from core.structures.horn_formula import parse_horn_formula
from core.structures.cnf_formula import parse_cnf_formula
from core.structures.grammar import parse_grammar_input


class GraphTests(unittest.TestCase):

    def test_parse_weighted_graph(self):
        graph, parameters = parse_graph("start = 2\n0 1 5\n1 2\n# комментарий\n4")
        self.assertEqual(graph.vertex_count, 5)
        self.assertEqual(graph.get_edge_count(), 2)
        self.assertEqual(graph.edges[0], (0, 1, 5))
        self.assertEqual(graph.edges[1], (1, 2, 1))
        self.assertEqual(parameters["start"], "2")
        self.assertFalse(graph.directed)

    def test_directed_graph(self):
        graph, parameters = parse_graph("directed = yes\n0 1\n1 2")
        self.assertTrue(graph.directed)
        self.assertTrue(graph.has_edge(0, 1))
        self.assertFalse(graph.has_edge(1, 0))

    def test_text_round_trip(self):
        graph, parameters = parse_graph("0 1 3\n1 2 4\n5")
        again, parameters = parse_graph(graph_to_text(graph))
        self.assertEqual(again.edges, graph.edges)
        self.assertEqual(again.vertex_count, graph.vertex_count)

    def test_bad_line(self):
        with self.assertRaises(ValueError):
            parse_graph("0 1 2 3")
        with self.assertRaises(ValueError):
            parse_graph("a b")
        with self.assertRaises(ValueError):
            parse_graph("# пусто")


class CircuitTests(unittest.TestCase):

    def test_parse_circuit(self):
        circuit = parse_circuit("x = 1\ny = 0\ng = AND x y\nh = NOT g")
        self.assertEqual(circuit.get_size(), 4)
        self.assertEqual(circuit.gates[2].gate_type, GATE_AND)
        self.assertEqual(circuit.gates[2].inputs, [0, 1])
        self.assertEqual(circuit.output, 3)
        self.assertEqual(circuit.get_depth(), 2)

    def test_output_line(self):
        circuit = parse_circuit("x = 1\ny = 0\ng = OR x y\nh = NOT g\noutput = g")
        self.assertEqual(circuit.output, 2)

    def test_round_trip(self):
        text = "x = 1\ny = 0\ng = NAND x y\nh = NOR g x\noutput = g"
        self.assertEqual(circuit_to_text(parse_circuit(text)), text)

    def test_errors(self):
        with self.assertRaises(ValueError):
            parse_circuit("x = 1\ng = AND x z")
        with self.assertRaises(ValueError):
            parse_circuit("x = 1\ng = XOR x x")
        with self.assertRaises(ValueError):
            parse_circuit("x = 1\ng = NOT x x")
        with self.assertRaises(ValueError):
            parse_circuit("x = 2")
        with self.assertRaises(ValueError):
            parse_circuit("x = 1\nx = 0")

    def test_monotone(self):
        self.assertTrue(parse_circuit("x = 1\ny = 1\ng = AND x y").is_monotone())
        self.assertFalse(parse_circuit("x = 1\ng = NOT x").is_monotone())


class FormulaTests(unittest.TestCase):

    def test_horn_formula(self):
        formula = parse_horn_formula("-> a\na, b -> c\nc ->")
        self.assertEqual(formula.get_clause_count(), 3)
        self.assertTrue(formula.clauses[0].is_fact())
        self.assertTrue(formula.clauses[2].is_goal())
        self.assertEqual(formula.clauses[1].to_cnf_text(), "(¬a ∨ ¬b ∨ c)")
        self.assertEqual(formula.variables, ["a", "b", "c"])

    def test_horn_errors(self):
        with self.assertRaises(ValueError):
            parse_horn_formula("a b")
        with self.assertRaises(ValueError):
            parse_horn_formula("a -> b c")

    def test_cnf_formula(self):
        formula = parse_cnf_formula("a | -b\n!a c\n¬c")
        self.assertEqual(formula.get_variable_count(), 3)
        self.assertEqual(formula.clauses, [[1, -2], [-1, 3], [-3]])
        self.assertFalse(parse_cnf_formula("a b c").is_2cnf())

    def test_grammar(self):
        grammar, word = parse_grammar_input("S -> A B | a\nA -> a\nB -> b\nword = ab")
        self.assertEqual(grammar.start_symbol, "S")
        self.assertEqual(len(grammar.binary_rules), 1)
        self.assertEqual(len(grammar.terminal_rules), 3)
        self.assertEqual(word, ["a", "b"])

    def test_grammar_errors(self):
        with self.assertRaises(ValueError):
            parse_grammar_input("S -> A B C\nword = a")
        with self.assertRaises(ValueError):
            parse_grammar_input("S -> a")


if __name__ == "__main__":
    unittest.main()
