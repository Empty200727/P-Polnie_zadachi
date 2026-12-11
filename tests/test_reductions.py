"""Тесты сведений между задачами (папка core/reductions)."""

import unittest

from core.structures.circuit import parse_circuit
from core.p_complete.circuit_value import evaluate_circuit
from core.reductions.cvp_to_monotone import convert_to_monotone
from core.reductions.monotone_to_horn import reduce_monotone_to_horn
from core.reductions.cvp_to_nor import convert_to_nor
from core.reductions.nor_to_lfmis import reduce_nor_to_lfmis
from core.reductions.reduction_chain import (run_horn_chain, run_lfmis_chain,
                                             check_reductions_on_random_circuits)
from core.analysis.generators import generate_random_circuit


XOR_TEXT = "a = 1\nb = 0\nna = NOT a\nnb = NOT b\nl = AND a nb\nr = AND na b\nx = OR l r"


class MonotoneTests(unittest.TestCase):

    def test_result_is_monotone(self):
        data = convert_to_monotone(parse_circuit(XOR_TEXT))
        self.assertTrue(data["circuit"].is_monotone())
        self.assertEqual(evaluate_circuit(data["circuit"], False).answer, 1)

    def test_size_grows_linearly(self):
        for seed in range(10):
            circuit = generate_random_circuit(5, 30, seed)
            monotone = convert_to_monotone(circuit)["circuit"]
            self.assertTrue(monotone.get_size() <= 2 * circuit.get_size())

    def test_horn_formula(self):
        monotone = convert_to_monotone(parse_circuit(XOR_TEXT))["circuit"]
        data = reduce_monotone_to_horn(monotone)
        self.assertTrue(data["formula"].get_clause_count() > 0)
        with self.assertRaises(ValueError):
            reduce_monotone_to_horn(parse_circuit(XOR_TEXT))


class NorTests(unittest.TestCase):

    def test_result_uses_only_nor(self):
        data = convert_to_nor(parse_circuit(XOR_TEXT))
        self.assertTrue(data["circuit"].uses_only_nor())
        self.assertEqual(evaluate_circuit(data["circuit"], False).answer, 1)

    def test_lfmis_graph(self):
        nor_circuit = convert_to_nor(parse_circuit(XOR_TEXT))["circuit"]
        data = reduce_nor_to_lfmis(nor_circuit)
        self.assertEqual(data["graph"].vertex_count, nor_circuit.get_size() + 1)
        with self.assertRaises(ValueError):
            reduce_nor_to_lfmis(parse_circuit(XOR_TEXT))


class ChainTests(unittest.TestCase):

    def test_chains_on_all_inputs_of_xor(self):
        for a in range(2):
            for b in range(2):
                text = XOR_TEXT.replace("a = 1", "a = " + str(a)).replace("b = 0", "b = " + str(b))
                circuit = parse_circuit(text)
                horn = run_horn_chain(circuit)
                lfmis = run_lfmis_chain(circuit)
                self.assertEqual(horn["original_value"], (a + b) % 2)
                self.assertTrue(horn["all_equal"])
                self.assertTrue(lfmis["all_equal"])

    def test_random_circuits(self):
        matches, total = check_reductions_on_random_circuits(150, 4, 15, 7)
        self.assertEqual(matches, total)


if __name__ == "__main__":
    unittest.main()
