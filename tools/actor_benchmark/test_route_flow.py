"""Sealed ABP1 fixtures for the campaign flow comparator, without game assets."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import report
import route_flow


def fixture(path, rows, *, method="3", missing=None, twice=False, unsealed=False):
    sites = [["ENGINE", "Com_Frame", "scope"], ["SERVER", "SV_Tick", "scope"],
             ["SERVER", "SV_EarlyWork", "scope"]]
    sites += [["GAME", "campaign_flow_" + k, "work"] for k in ("mark", *route_flow.KEYS)]
    metadata = json.dumps(dict(sites=sites, version=1, sealed_edges=True,
                               campaign_input={"version": 1, "step": 25},
                               campaign_flow={"version": 1, "sha256": method * 64})).encode("ascii")
    data = bytearray(report.PREAMBLE.pack(0x31504241, 1, len(metadata), 3584, 10000000) + metadata)
    for frame, (clock, values) in enumerate(rows, 1):
        measures = [2 if twice else 1, *(1 + v for v in values)]
        counters = [report.ROW.pack(i, 0, *([0] * 12), v, 0)
                    for i, v in enumerate(measures, 3) if i != missing]
        for kind in (2, 1):
            data += report.HEADER.pack(kind, frame, clock, 1 + len(counters), 0, 0, 0, 0, 30, 80, 1)
            data += report.ROW.pack(kind - 1, 1, 30, 30, 30, 30, *([0] * 10))
            data += b"".join(counters)
    data += report.HEADER.pack(4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
    if not unsealed:
        data += b"ABP1END\n"
    path.write_bytes(data)


class Flow(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.a, self.b = (Path(temp.name) / p for p in ("a.bin", "b.bin"))
        self.one = (50, [0, 2166136261, 2654435769, 0, 2166136261, 2654435769])
        self.two = (100, [9, 1, 2, 1, 7, 0xffffffff])
        self.rows = [self.one, self.two]
        fixture(self.a, self.rows)

    def test_equal_and_single_changes(self):
        fixture(self.b, self.rows)
        match = route_flow.compare(self.a, self.b, 50, 150)
        self.assertEqual(match["status"], "MATCHED_SAMPLES")
        self.assertEqual(match["before"]["statements"], 9)
        self.assertEqual(match["after"]["drops"], 1)
        for k, field in enumerate(route_flow.KEYS):
            changed = list(self.two[1])
            changed[k] ^= 1
            fixture(self.b, [self.one, (100, changed)])
            result = route_flow.compare(self.a, self.b, 50, 150)
            self.assertEqual(result["status"], "DIVERGED")
            self.assertEqual(result["different_ticks"], 1)
            self.assertEqual(result["first_difference"], {"time": 100, "fields": [field]})

    def test_malformed(self):
        for args in (dict(method="4"), dict(missing=5), dict(twice=True), dict(unsealed=True)):
            fixture(self.b, self.rows, **args)
            with self.assertRaises(ValueError):
                route_flow.compare(self.a, self.b, 50, 150)
        for rows in ([self.one], [self.two], self.rows[::-1], [self.one, *self.rows],
                     [self.one, (100, [0, 0, 0, 0, 0, 1 << 32])]):
            fixture(self.b, rows)
            with self.assertRaises(ValueError):
                route_flow.compare(self.a, self.b, 50, 150)

    def test_range(self):
        fixture(self.b, self.rows)
        for start, stop in ((50, 100), (100, 100), (50, 200), (75, 150), (0, 150)):
            with self.assertRaises(ValueError):
                route_flow.compare(self.a, self.b, start, stop)
        with self.assertRaises(ValueError):
            route_flow.compare(self.a, self.a, 50, 150)


if __name__ == "__main__":
    unittest.main()
