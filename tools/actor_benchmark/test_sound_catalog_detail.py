"""Verify sound probe staging without a compiler or game installation."""
import json
from pathlib import Path
import unittest

import instrument


DETAIL = json.loads((Path(__file__).with_name("points") / "audio_catalog_detail.json").read_text("utf8"))
BASE = json.loads((instrument.HERE / "points/audio.json").read_text("utf8"))
BASE = [s for s in BASE if s["path"] in {p["path"] for p in DETAIL}]
FS = "qcommon/fs_cod1_sound_catalog.inc"


def stage(hot, memory, extra=True):
    return instrument.staging(instrument.ROOT, BASE + (DETAIL if extra else []),
                              trace_memory=memory, hot=hot)


class SoundCatalogDetail(unittest.TestCase):
    def test_hot_only(self):
        for memory in (False, True):
            old, before, owners = stage(False, memory, False)
            new, after, actual = stage(False, memory)
            self.assertEqual((old, before.rows, owners), (new, after.rows, actual))

    def test_scope_and_order(self):
        for memory in (False, True):
            changes, sites, _ = stage(True, memory)
            self.assertTrue(all(b"C1PERF_" not in code for code in changes.values()))
            fs = changes[FS].decode()
            original = instrument.active(instrument.ROOT, FS).read_text("utf8")
            self.assertEqual(fs.count("fopen("), original.count("fopen("))
            for p in DETAIL:
                if p.get("wrap", True):
                    self.assertIn(("Sound", p["name"], "scope"), sites.rows)
            for tag, outcome in (("AliasProofOpen", "snd_csv_proof_opens"),
                                 ("AliasWaveOpen", "snd_wav_proof_opens")):
                start = fs.index("C1Perf_Begin(%d," % sites.labels[tag])
                end = fs.index("C1Perf_End();", start)
                self.assertEqual(fs[start:end].count("fopen("), 1)
                self.assertNotIn("return ", fs[start:end])
                yes = fs.index("C1Perf_Work(%d," % sites.labels[outcome], end)
                self.assertIn("if (z.file)", fs[end:yes])
                self.assertLess(yes, fs.index("if (!z.file)", end))
            # The CRT error has to be read before any instrumentation callback.
            begin = fs.index("_stat(path, &st)")
            end = fs.index("_get_doserrno", begin)
            self.assertNotIn("C1Perf_", fs[begin:end])
            self.assertLess(fs.index("C1Perf_Work(%d," % sites.labels["snd_csv_loose_probes"]), begin)
            self.assertLess(fs.index("C1Perf_Work(%d," % sites.labels["snd_wav_loose_probes"]), begin)
            self.assertEqual(fs.count("if (c1ProbeRefused) return 0;"), 2)
            for call in ("if (_stat(path, &st)", "if (stat(path, &st)"):
                start = fs.index(call)
                self.assertIn("C1Perf_Begin(%d," % sites.labels["AliasLooseStat"], fs[start-90:start])
                guard = fs.index("if (c1ProbeRefused) return 0;", start)
                self.assertLess(fs.index("c1ProbeRefused = 1;", start), fs.index("C1Perf_End();", start))
                self.assertLess(fs.index("C1Perf_End();", start), guard)
            span = fs.index("C1Perf_Work(%d," % sites.labels["snd_csv_span_bytes"])
            self.assertLess(fs.index("fread(p->work,"), span)
            self.assertLess(span, fs.index("for (k = i; k < last; ++k)"))
            parser = changes["game/bg_cod1_sound_absence56.inc"].decode()
            self.assertIn("R242ExactATRBytesEqual(prior,current,size)", parser)
            self.assertIn("C1Perf_Work(%d,size)" % sites.labels["snd_image_compare_bytes"], parser)


if __name__ == "__main__":
    unittest.main()
