"""A binary-heap priority queue - built from scratch - keeps the
smallest-priority item always reachable in O(1), with insertion,
extraction, and - the operation plain `heapq` can't give you
directly - `decrease_key` all running in O(log n).

## Why decrease_key needs an index map

A plain array-backed heap can tell you *what* the minimum is, but
not *where* any particular item currently sits, since sift-up and
sift-down reshuffle positions constantly. This implementation keeps
a second dict, `item -> its current index in the heap array`,
updated on every swap - so `decrease_key(item, ...)` can look the
item up directly instead of scanning the whole heap, then sift it
up from wherever it happens to be. This is exactly the operation
algorithms like Dijkstra's shortest path or Prim's MST rely on:
shrinking a node's priority in place as a shorter path is found,
without removing and re-inserting it.

## The heap invariant

Every node's priority is less than or equal to both its children's
(a min-heap). `_sift_up` restores this after an insertion or a
`decrease_key` by repeatedly swapping a too-small node with its
parent; `_sift_down` restores it after removing the root by
repeatedly swapping a too-large node with its smaller child. Both
only ever compare and swap along a single root-to-leaf path, which
is why each runs in O(log n).
"""

from __future__ import annotations

__all__ = ["PriorityQueue"]


class PriorityQueue:
    def __init__(self):
        self._heap = []  # list of [priority, item]
        self._index_of = {}  # item -> index in self._heap

    def __len__(self) -> int:
        return len(self._heap)

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def __contains__(self, item) -> bool:
        return item in self._index_of

    def _swap(self, i: int, j: int) -> None:
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
        self._index_of[self._heap[i][1]] = i
        self._index_of[self._heap[j][1]] = j

    def _sift_up(self, index: int) -> None:
        while index > 0:
            parent = (index - 1) // 2
            if self._heap[index][0] < self._heap[parent][0]:
                self._swap(index, parent)
                index = parent
            else:
                break

    def _sift_down(self, index: int) -> None:
        size = len(self._heap)
        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            smallest = index

            if left < size and self._heap[left][0] < self._heap[smallest][0]:
                smallest = left
            if right < size and self._heap[right][0] < self._heap[smallest][0]:
                smallest = right

            if smallest == index:
                break

            self._swap(index, smallest)
            index = smallest

    def push(self, item, priority) -> None:
        if item in self._index_of:
            raise ValueError("item is already in the queue; use decrease_key instead")
        self._heap.append([priority, item])
        self._index_of[item] = len(self._heap) - 1
        self._sift_up(len(self._heap) - 1)

    def peek_min(self):
        if self.is_empty():
            raise IndexError("peek_min from an empty priority queue")
        priority, item = self._heap[0]
        return item, priority

    def pop_min(self):
        if self.is_empty():
            raise IndexError("pop_min from an empty priority queue")

        priority, item = self._heap[0]
        last = self._heap.pop()
        del self._index_of[item]

        if self._heap:
            self._heap[0] = last
            self._index_of[last[1]] = 0
            self._sift_down(0)

        return item, priority

    def decrease_key(self, item, new_priority) -> None:
        if item not in self._index_of:
            raise KeyError("item is not in the queue")

        index = self._index_of[item]
        current_priority = self._heap[index][0]
        if new_priority > current_priority:
            raise ValueError("new_priority must not be greater than the current priority")

        self._heap[index][0] = new_priority
        self._sift_up(index)
