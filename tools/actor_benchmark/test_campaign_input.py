"""Verify that the campaign replay profile rejects incompatible command streams."""
import tempfile
from pathlib import Path
import unittest

import campaign_input as trace
import instrument


class Route(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            a = Path(folder) / "first"
            b = Path(folder) / "second"
            tape = b"".join(trace.ROW.pack(0x31524241, i, 50 * i, 2003, i * 50,
                                          bytes(36), bytes(12), b"pathfinder") for i in range(1, 5))
            self.assertEqual(len(tape), 4 * 132)
            for d in (a, b):
                d.mkdir()
                for side in ("client", "server"):
                    (d / ("ab-" + side + ".bin")).write_bytes(tape)
            self.assertEqual(trace.compare(a, b)["seed"], 2003)
            for side in ("client", "server"):
                for bad in (b"", tape[:-1], tape[:-132], tape[132:], tape[132:] + tape[:132],
                            tape[:132] + b"!" + tape[133:], tape[:225] + b"x" + tape[226:],
                            tape.replace(b"pathfinder", b"dawnville\0")):
                    target = b / ("ab-" + side + ".bin")
                    target.write_bytes(bad)
                    with self.assertRaises(ValueError):
                        trace.compare(a, b)
                    target.write_bytes(tape)

    def test_isolated_stage(self):
        for hot in (False, True):
            layer, _, inputs = instrument.staging(instrument.ROOT, instrument.load(instrument.HERE / "points"), hot=hot)
            for body in layer.values():
                self.assertNotIn(b"C1RouteAppend", body)
            bad = dict(layer)
            bad["game/g_main.c"] = bad["game/g_main.c"].replace(b"C1Perf_MapSeed", b"MissingSelector")
            staged, pins = bad.copy(), inputs.copy()
            with self.assertRaises(ValueError):
                trace.stage(instrument.ROOT, bad, inputs, instrument.active, instrument.once)
            self.assertEqual(staged, bad)
            self.assertEqual(pins, inputs)
            info = trace.stage(instrument.ROOT, layer, inputs, instrument.active, instrument.once)
            self.assertEqual(info["step"], 25)
            for file, marker in (("client/cl_input.c", b"C1RouteClient(cmd);"),
                                 ("server/sv_client.c", b"C1RouteAccepted(cl,cmd);"),
                                 ("game/g_main.c", b"(unsigned)randomSeed!=g_profileMapSeed")):
                self.assertEqual(layer[file].count(marker), 1)
                self.assertIn(file, inputs)
            self.assertEqual(layer["game/g_main.c"].count(b"g_profileMapSeed = C1Perf_MapSeed("), 1)
            with self.assertRaises(ValueError):
                trace.stage(instrument.ROOT, layer, inputs, instrument.active, instrument.once)


if __name__ == "__main__":
    unittest.main()
