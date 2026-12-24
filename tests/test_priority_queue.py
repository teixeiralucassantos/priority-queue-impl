import random

import pytest

from priority_queue_impl import PriorityQueue


class TestBasicOrdering:
    def test_pops_items_in_ascending_priority_order(self):
        pq = PriorityQueue()
        items = [(5, "e"), (3, "c"), (1, "a"), (4, "d"), (2, "b")]
        for priority, item in items:
            pq.push(item, priority)

        popped = [pq.pop_min() for _ in range(len(items))]
        assert popped == [(item, priority) for priority, item in sorted(items)]

    def test_peek_min_does_not_remove_the_item(self):
        pq = PriorityQueue()
        pq.push("a", 5)
        pq.push("b", 1)
        assert pq.peek_min() == ("b", 1)
        assert len(pq) == 2


class TestEmptyQueueErrors:
    def test_pop_min_on_empty_queue_raises(self):
        with pytest.raises(IndexError):
            PriorityQueue().pop_min()

    def test_peek_min_on_empty_queue_raises(self):
        with pytest.raises(IndexError):
            PriorityQueue().peek_min()


class TestDecreaseKey:
    def test_decrease_key_can_make_an_item_the_new_minimum(self):
        pq = PriorityQueue()
        pq.push("x", 10)
        pq.push("y", 5)
        pq.push("z", 20)
        pq.decrease_key("z", 1)
        assert pq.pop_min() == ("z", 1)

    def test_decrease_key_to_a_higher_value_is_rejected(self):
        pq = PriorityQueue()
        pq.push("x", 5)
        with pytest.raises(ValueError):
            pq.decrease_key("x", 10)

    def test_decrease_key_on_a_missing_item_raises(self):
        pq = PriorityQueue()
        with pytest.raises(KeyError):
            pq.decrease_key("ghost", 1)


class TestDuplicatePush:
    def test_pushing_the_same_item_twice_is_rejected(self):
        pq = PriorityQueue()
        pq.push("a", 1)
        with pytest.raises(ValueError):
            pq.push("a", 2)


class TestRandomStressAgainstSorted:
    def test_pop_order_always_matches_a_full_sort_of_the_pushed_priorities(self):
        """The core correctness property: whatever order items are
        pushed in, popping them one at a time must reproduce
        exactly the sorted order of their priorities - the defining
        guarantee of a priority queue - across many random sizes."""
        rng = random.Random(0)
        for _trial in range(50):
            n = rng.randint(1, 100)
            pairs = [(rng.randint(0, 1000), f"item{i}") for i in range(n)]

            pq = PriorityQueue()
            for priority, item in pairs:
                pq.push(item, priority)

            results = []
            while not pq.is_empty():
                _item, priority = pq.pop_min()
                results.append(priority)

            assert results == sorted(p for p, _ in pairs)


class TestDijkstraBuiltOnTop:
    def test_shortest_paths_match_a_known_hand_computed_graph(self):
        """decrease_key is the operation Dijkstra's algorithm
        depends on: shrinking a node's distance in place as a
        shorter path is discovered, without removing and
        re-inserting it."""

        def dijkstra(graph, start):
            dist = {start: 0}
            pq = PriorityQueue()
            pq.push(start, 0)
            visited = set()
            while not pq.is_empty():
                u, d = pq.pop_min()
                if u in visited:
                    continue
                visited.add(u)
                for v, weight in graph.get(u, []):
                    new_dist = d + weight
                    if v not in dist or new_dist < dist[v]:
                        dist[v] = new_dist
                        if v in pq:
                            pq.decrease_key(v, new_dist)
                        else:
                            pq.push(v, new_dist)
            return dist

        graph = {
            "A": [("B", 4), ("C", 1)],
            "B": [("D", 1)],
            "C": [("B", 2), ("D", 5)],
            "D": [],
        }
        assert dijkstra(graph, "A") == {"A": 0, "B": 3, "C": 1, "D": 4}
