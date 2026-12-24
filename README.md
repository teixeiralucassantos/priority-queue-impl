# priority-queue-impl

A binary-heap priority queue - built entirely from scratch - keeps
the smallest-priority item always reachable in O(1), with
insertion, extraction, and `decrease_key` all running in O(log n).

## Decisions worth knowing

- **Why `decrease_key` needs an index map**: a plain array-backed
  heap can tell you *what* the minimum is, but not *where* any
  particular item currently sits, since sift-up/down constantly
  reshuffle positions. A second dict (`item -> current index`),
  kept in sync on every swap, lets `decrease_key` look an item up
  directly instead of scanning the whole heap. This is exactly the
  operation Dijkstra's shortest path or Prim's MST relies on:
  shrinking a node's priority in place as a shorter path is found.
- **The heap invariant**: every node's priority is <= both its
  children's. `_sift_up` and `_sift_down` only ever compare and
  swap along a single root-to-leaf path, which is why each runs in
  O(log n).

## Usage

```python
from priority_queue_impl import PriorityQueue

pq = PriorityQueue()
pq.push("task", priority=5)
pq.decrease_key("task", 1)   # priority can only decrease
item, priority = pq.pop_min()
```

## Tests

`pytest` (10 tests, including a `decrease_key`-driven Dijkstra
cross-checked against a hand-computed graph) plus an end-to-end
demo: an ER triage queue (including a worsening patient jumping
the queue via `decrease_key`) and a deadline-based task scheduler.

- `test_pop_order_always_matches_a_full_sort_of_the_pushed_priorities`
  is the strongest available correctness check - across 50 random
  trials, popping every item must reproduce exactly the sorted
  order of the priorities pushed, the defining guarantee of a
  priority queue.

## Known limitations

- Items pushed must be hashable and unique (used as dict keys for
  the index map) - duplicate pushes of the same item are rejected
  rather than silently allowing two entries.
- Not thread-safe - concurrent pushes/pops from multiple threads
  could corrupt the heap without external locking.
