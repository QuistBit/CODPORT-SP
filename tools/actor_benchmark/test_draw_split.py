"""Independent follow probe observations must agree with recorded draw events."""
from copy import deepcopy
import unittest

from draw_split import verify


def capture(drain, fast):
    owner = dict(entity=51, epoch=[1, 2], generation=3, sample=124550, part=1, lod=0, handle=8)
    base = dict(frame=63, time_ms=124600, view_ms=124580, kind="probe", pre=0, post=0,
                cycles=100, drained=0, state_seen=0, eye_seen=0, **owner)
    head = dict(base, ordinal=5, role=2, shader=10, tex=6, state=0x100,
                verts=412, indexes=2220, ticks=1)
    eye = dict(base, ordinal=8, role=1, shader=20, tex=7, state=0x10000165,
               verts=127, indexes=384, ticks=2 if fast else 35, state_seen=2,
               eye_seen=1, drained=int(drain), pre=10 if drain else 0, post=5 if drain else 0)
    split = [dict(kind="begin", version=1, hz=10000, mode="drain" if drain else "observe"),
             head, eye, dict(kind="end", dropped=0, drains=int(drain), targets=1)]
    draws = [dict(kind="begin", version=1, hz=10000, threshold=20)]
    for p, shape, material in ((head, [(2, 2220)], "skins/flesh@testhead05"),
                               (eye, [(0, 336), (1, 48)], "skins/flesh_masked@eyesteeth")):
        if p is eye and fast:
            continue
        batch = [dict(owner, shader=p["shader"], surface=i, indexes=n, prior_handle=8, prior_lod=1)
                 for i, n in shape]
        d = {k: p[k] for k in ("frame", "time_ms", "view_ms", "ordinal", "shader", "state",
                               "indexes", "verts", "ticks")}
        d.update(kind="draw", scene=1, hud=False, portal=False, subset=0, stage=0, primitives=2,
                 batch_indexes=p["indexes"], omitted=0, tex_cache=[p["tex"]], peak=int(p["ticks"]>=20),
                 material=material, batch_actors=batch, change=int(p is head))
        d["pass"] = "generic"
        draws.append(d)
    draws.append(dict(kind="end", dropped=0, unmapped=0, omitted=0))
    return split, draws


class DrawSplitTest(unittest.TestCase):
    def test_scoped_completion(self):
        for drain in (False, True):
            for fast in (False, True):
                s, d = capture(drain, fast)
                self.assertEqual(verify(s, d), [(s[1], s[2])])
                for i, key, value in ((0, "hz", 0), (1, "drained", 1), (2, "state", 0x100),
                                      (2, "role", 5), (2, "pre", -1), (2, "drained", int(not drain)),
                                      (2, "generation", 2), (2, "sample", 124500), (2, "view_ms", 124550),
                                      (2, "handle", 7), (2, "verts", 128), (2, "ordinal", 5),
                                      (2, "eye_seen", 0), (-1, "dropped", 1), (-1, "drains", 2),
                                      (-1, "targets", 2)):
                    broken = deepcopy(s)
                    broken[i][key] = value
                    with self.assertRaises(ValueError):
                        verify(broken, d)
                for key, value in (("entity", 50), ("part", 0), ("prior_lod", 0), ("prior_handle", 2)):
                    broken = deepcopy(d)
                    broken[1]["batch_actors"][0][key] = value
                    with self.assertRaises(ValueError):
                        verify(s, broken)
                if fast:
                    s[2]["ticks"] = 20
                    with self.assertRaises(ValueError):
                        verify(s, d)
                else:
                    d[2]["batch_actors"][0]["surface"] = 1
                    with self.assertRaises(ValueError):
                        verify(s, d)


if __name__ == "__main__":
    unittest.main()
