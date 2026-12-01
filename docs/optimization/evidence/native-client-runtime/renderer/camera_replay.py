"""Combine archived refdefs and fixed archived poses. All tests run offline."""
import argparse
from collections import Counter
import itertools
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROUTES = HERE.parents[1] / "client-audit/routes"
sys.path.insert(0, str(ROUTES))
from cohort import camera_data

# Double precision geometry on textual traces. Report any near-boundary case separately.
EPS = .02


def planes(cameras):
    origins = np.asarray([r[1] for r in cameras])
    axes = np.asarray([r[2] for r in cameras])
    result = []
    for k in (1, 2):
        ang = np.radians([r[2+k] / 2 for r in cameras])
        direction = axes[:, 0] * np.sin(ang)[:, None]
        component = axes[:, k] * np.cos(ang)[:, None]
        result.extend([direction + component, direction - component])
    normals = np.stack(result, axis=1)
    distances = np.einsum("npk,nk->np", normals, origins)
    return normals, distances


def corners(pose, which):
    limits = np.asarray(pose[which]).reshape(2, 3)
    result = np.asarray(list(itertools.product(*limits.T)))
    # Source XModel mins/maxs in 4D8910 are scaled by the largest axis length;
    # the sampled entities have unit axes. Its resulting box is world-aligned.
    if which != "file":
        pitch, yaw, roll = pose["angles"]
        assert pitch == 0 and roll == 0
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        x, y = result[:, 0].copy(), result[:, 1].copy()
        result[:, 0], result[:, 1] = x*c-y*s, x*s+y*c
    return result + pose["origin"]


def compare(pose, views, cams):
    normals, distances = views
    margins = {}
    slabs = np.zeros(len(cams), dtype=bool)
    for key in ("file", "legacy", "exact"):
        offsets = np.einsum("npk,vk->npv", normals, corners(pose, key)) - distances[:, :, None]
        margins[key] = offsets.max(axis=2).min(axis=1)
        if key == "exact":
            # At least one real vertex attains every exact extremum. When all
            # four corners of its slab are inside, that vertex must be inside.
            for bit in (1,2,4):
                for polarity in (False, True):
                    ix = [i for i in range(8) if bool(i & bit) == polarity]
                    slabs |= offsets[:, :, ix].min(axis=(1,2)) > EPS
    near = np.stack([np.abs(v) <= EPS for v in margins.values()]).any(axis=0)
    file, old, exact = [margins[k] > 0 for k in ("file", "legacy", "exact")]
    decision = Counter((int(a), int(b), int(c)) for a,b,c in zip(file,old,exact))
    proven = ~file & old & slabs & ~near
    first = next((i for i,v in enumerate(proven) if v), None)
    return dict(case=pose["case"], decisions={"".join(map(str,k)): v for k,v in sorted(decision.items())},
                near_boundary=int(near.sum()), proven_vertices_lost=int(proven.sum()),
                first_proven=None if first is None else dict(qpc_ns=cams[first][0],
                    margins={k:float(v[first]) for k,v in margins.items()}))


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--check", type=Path)
    args = arg.parse_args()
    poses = json.loads((HERE/"bounds.json").read_text())["poses"]
    by_route = {}
    for source in ("retail-course","b01-60","phase-60"):
        cams = camera_data(ROUTES/source, source=="retail-course")
        views = planes(cams)
        by_route[source] = dict(refdefs=len(cams), cases=[compare(p,views,cams) for p in poses])
    synthetic = []
    for p in poses:
        x,y,z = p["origin"]
        fy = 73.7397919
        tilt = math.radians(fy/2)
        s,c = math.sin(tilt), math.cos(tilt)
        cams = [(None,(x,y-512,z+64),((0,c,s),(1,0,0),(0,-s,c)),90.,fy)]
        synthetic.append(compare(p,planes(cams),cams))
    assert sum(row["proven_vertices_lost"] for row in synthetic) == 4
    observed = dict(decisions_key="file,old,exact AABB admitted (1) / rejected (0)",
                    boundary_epsilon=EPS, archived_refdefs=by_route, synthetic_edge=synthetic)
    if args.check:
        assert observed == json.loads(args.check.read_text())
    print(json.dumps(observed,indent=2))


if __name__ == "__main__":
    main()
