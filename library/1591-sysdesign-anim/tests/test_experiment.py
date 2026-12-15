import unittest

from sdanim import cache_trace


class CacheTraceTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(list(cache_trace([])), [])

    def test_repeat(self):
        events = list(cache_trace("A" * 10))
        self.assertEqual(events, [("A", False, 1)] + [("A", True, 1)] * 9)

    def test_unique(self):
        events = list(cache_trace(range(10)))
        self.assertEqual(events, [(i, False, i + 1) for i in range(10)])

    def test_interleaved_and_cold_restart(self):
        self.assertEqual(list(cache_trace("ABA")),
                         [("A", False, 1), ("B", False, 2), ("A", True, 2)])
        self.assertEqual(list(cache_trace("A")), [("A", False, 1)])
