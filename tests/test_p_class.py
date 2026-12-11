"""Тесты алгоритмов для задач класса P (папка core/p_class)."""

import unittest

from core.structures.graph import parse_graph, Graph
from core.structures.cnf_formula import parse_cnf_formula
from core.p_class.dijkstra import dijkstra, get_path, INFINITY
from core.p_class.kruskal import kruskal, DisjointSetUnion
from core.p_class.two_sat import solve_2sat, check_assignment
from core.exponential.sat_brute_force import solve_sat_brute_force
from core.analysis.generators import generate_connected_graph, generate_cnf_formula


def floyd_distances(graph):
    """Эталон для проверки Дейкстры - алгоритм Флойда - Уоршелла."""
    n = graph.vertex_count
    distance = []
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(0)
            else:
                row.append(INFINITY)
        distance.append(row)
    for edge in graph.edges:
        u = edge[0]
        v = edge[1]
        distance[u][v] = min(distance[u][v], edge[2])
        if not graph.directed:
            distance[v][u] = min(distance[v][u], edge[2])
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if distance[i][k] + distance[k][j] < distance[i][j]:
                    distance[i][j] = distance[i][k] + distance[k][j]
    return distance


class DijkstraTests(unittest.TestCase):

    def test_example(self):
        graph, parameters = parse_graph("0 1 7\n0 2 9\n0 5 14\n1 2 10\n1 3 15\n2 3 11\n2 5 2\n3 4 6\n4 5 9")
        result = dijkstra(graph, 0)
        self.assertEqual(result.answer, [0, 7, 9, 20, 20, 11])
        self.assertEqual(get_path(result.details["previous"], 0, 4), [0, 2, 5, 4])

    def test_unreachable(self):
        graph, parameters = parse_graph("0 1 3\n2 3 1")
        result = dijkstra(graph, 0)
        self.assertEqual(result.answer[2], INFINITY)
        self.assertEqual(get_path(result.details["previous"], 0, 3), [])

    def test_negative_weight(self):
        graph, parameters = parse_graph("0 1 -1")
        with self.assertRaises(ValueError):
            dijkstra(graph, 0)

    def test_random_graphs_against_floyd(self):
        for seed in range(20):
            graph = generate_connected_graph(12, 10, 30, seed)
            expected = floyd_distances(graph)
            result = dijkstra(graph, 0, False)
            self.assertEqual(result.answer, expected[0])


class KruskalTests(unittest.TestCase):

    def test_example(self):
        graph, parameters = parse_graph("0 1 7\n0 3 5\n1 2 8\n1 3 9\n1 4 7\n2 4 5\n3 4 15\n3 5 6\n4 5 8\n4 6 9\n5 6 11")
        result = kruskal(graph)
        self.assertEqual(result.answer, 39)
        self.assertEqual(len(result.details["tree_edges"]), 6)
        self.assertTrue(result.details["is_spanning_tree"])

    def test_forest(self):
        graph, parameters = parse_graph("0 1 4\n1 2 2\n3 4 1")
        result = kruskal(graph)
        self.assertEqual(result.answer, 7)
        self.assertFalse(result.details["is_spanning_tree"])

    def test_disjoint_set_union(self):
        dsu = DisjointSetUnion(5)
        self.assertTrue(dsu.union(0, 1))
        self.assertTrue(dsu.union(1, 2))
        self.assertFalse(dsu.union(0, 2))
        self.assertEqual(dsu.find(0), dsu.find(2))
        self.assertNotEqual(dsu.find(0), dsu.find(3))

    def test_directed_graph_rejected(self):
        graph = Graph(2, True)
        graph.add_edge(0, 1, 1)
        with self.assertRaises(ValueError):
            kruskal(graph)


class TwoSatTests(unittest.TestCase):

    def test_satisfiable(self):
        formula = parse_cnf_formula("a | b\n-a | c\n-b | -c\nc | d\n-d | b")
        result = solve_2sat(formula)
        self.assertTrue(result.answer)
        self.assertTrue(check_assignment(formula, result.details["assignment"]))

    def test_unsatisfiable(self):
        formula = parse_cnf_formula("a | b\na | -b\n-a | b\n-a | -b")
        self.assertFalse(solve_2sat(formula).answer)

    def test_unit_clauses(self):
        formula = parse_cnf_formula("a\n-a | b\n-b")
        self.assertFalse(solve_2sat(formula).answer)

    def test_random_against_brute_force(self):
        for seed in range(40):
            formula = generate_cnf_formula(6, 10, 2, seed)
            fast = solve_2sat(formula, False)
            slow = solve_sat_brute_force(formula, True)
            self.assertEqual(fast.answer, slow.answer)
            if fast.answer:
                self.assertTrue(check_assignment(formula, fast.details["assignment"]))

    def test_3cnf_rejected(self):
        with self.assertRaises(ValueError):
            solve_2sat(parse_cnf_formula("a b c"))


if __name__ == "__main__":
    unittest.main()
