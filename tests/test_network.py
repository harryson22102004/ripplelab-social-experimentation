import unittest

from ripplelab.engine import (
    assign_by_community,
    assign_individual,
    build_network,
    simulate_trial,
)


class NetworkTests(unittest.TestCase):
    def test_graph_is_undirected_and_has_no_self_edges(self):
        graph = build_network(users=60, communities=3, within_probability=1.0,
                              between_probability=0.0, seed=19)
        for user, neighbors in graph.adjacency.items():
            self.assertNotIn(user, neighbors)
            for neighbor in neighbors:
                self.assertIn(user, graph.adjacency[neighbor])

    def test_individual_assignment_is_reproducible(self):
        graph = build_network(users=120, communities=6, seed=7)
        first = assign_individual(graph, treatment_share=0.5, seed=23)
        second = assign_individual(graph, treatment_share=0.5, seed=23)
        self.assertEqual(first, second)
        self.assertEqual(set(first), set(graph.adjacency))
        self.assertGreater(sum(first.values()), 35)
        self.assertLess(sum(first.values()), 85)

    def test_cluster_assignment_is_constant_within_community(self):
        graph = build_network(users=120, communities=6, seed=11)
        assigned = assign_by_community(graph, treatment_share=0.5, seed=31)
        for user, community in graph.community.items():
            peers = [other for other, group in graph.community.items()
                     if group == community]
            self.assertEqual({assigned[peer] for peer in peers}, {assigned[user]})

    def test_simulated_exposure_is_a_fraction(self):
        graph = build_network(users=100, communities=5, seed=41)
        assigned = assign_individual(graph, seed=13)
        rows = simulate_trial(graph, assigned, seed=17)
        self.assertEqual(len(rows), 100)
        for row in rows:
            self.assertGreaterEqual(row["treated_neighbor_share"], 0.0)
            self.assertLessEqual(row["treated_neighbor_share"], 1.0)
            self.assertIn(row["outcome"], (0, 1))


if __name__ == "__main__":
    unittest.main()
