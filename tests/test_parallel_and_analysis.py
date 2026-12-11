"""Тесты моделирования параллельных вычислений и анализа сложности."""

import unittest

from core.parallel.parallel_simulator import (get_level_widths, ceil_div, simulate,
                                              build_schedule, speedup_table)
from core.analysis.generators import generate_tree_circuit, generate_chain_circuit, generate_random_circuit
from core.analysis.complexity_fit import (least_squares_slope, estimate_polynomial_degree,
                                          estimate_exponential_base)
from core.analysis.benchmark import get_benchmark_tasks, find_task, measure, format_seconds


class ParallelTests(unittest.TestCase):

    def test_ceil_div(self):
        self.assertEqual(ceil_div(7, 2), 4)
        self.assertEqual(ceil_div(8, 2), 4)
        self.assertEqual(ceil_div(0, 3), 0)

    def test_tree_circuit(self):
        circuit = generate_tree_circuit(16, 1)
        self.assertEqual(get_level_widths(circuit), [8, 4, 2, 1])
        data = simulate(circuit, 16)
        self.assertEqual(data["work"], 15)
        self.assertEqual(data["depth"], 4)
        self.assertEqual(data["time"], 4)
        self.assertEqual(simulate(circuit, 1)["time"], 15)

    def test_chain_circuit_has_no_speedup(self):
        circuit = generate_chain_circuit(16, 1)
        data = simulate(circuit, 16)
        self.assertEqual(data["depth"], 15)
        self.assertEqual(data["time"], 15)
        self.assertAlmostEqual(data["speedup"], 1.0)

    def test_brent_bound(self):
        for seed in range(10):
            circuit = generate_random_circuit(6, 40, seed)
            for row in speedup_table(circuit, [1, 2, 4, 8]):
                self.assertTrue(row["time"] <= row["brent_bound"])
                self.assertTrue(row["time"] >= row["depth"])

    def test_schedule(self):
        circuit = generate_tree_circuit(8, 1)
        schedule = build_schedule(circuit, 2)
        self.assertEqual(len(schedule), simulate(circuit, 2)["time"])
        for tact in schedule:
            self.assertTrue(len(tact) <= 2)

    def test_bad_processor_count(self):
        with self.assertRaises(ValueError):
            simulate(generate_tree_circuit(4, 1), 0)


class ComplexityFitTests(unittest.TestCase):

    def test_slope(self):
        self.assertAlmostEqual(least_squares_slope([1, 2, 3], [2, 4, 6]), 2.0)

    def test_polynomial_degree(self):
        sizes = [10, 20, 40, 80]
        values = []
        for n in sizes:
            values.append(5 * n * n * n)
        self.assertAlmostEqual(estimate_polynomial_degree(sizes, values), 3.0)

    def test_exponential_base(self):
        sizes = [4, 5, 6, 7, 8]
        values = []
        for n in sizes:
            values.append(3 * 2 ** n)
        self.assertAlmostEqual(estimate_exponential_base(sizes, values), 2.0)


class BenchmarkTests(unittest.TestCase):

    def test_all_tasks_run(self):
        for task in get_benchmark_tasks():
            size = task.sizes[0]
            measurement = measure(task, size, 1, 1)
            self.assertTrue(measurement.operations > 0)
            self.assertTrue(measurement.seconds >= 0)

    def test_find_task(self):
        self.assertEqual(find_task("cvp").key, "cvp")
        with self.assertRaises(ValueError):
            find_task("unknown")

    def test_format_seconds(self):
        self.assertTrue(len(format_seconds(0.0012)) > 0)


if __name__ == "__main__":
    unittest.main()
