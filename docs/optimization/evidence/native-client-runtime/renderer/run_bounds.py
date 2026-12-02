"""Rebuild the x86 pose-bounds check using locally installed v14 resources."""
import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
MODELS = ["character_airborne_101", "character_airborne", "character_airborne_101slvup",
          "basehead_a_02", "gear_US_helmet_net"]
POSE_HASH = "18aad44a4c4210ef13cf03e40fab69fbd0713827cb708e828dade5ea422e79c5"
spec = importlib.util.spec_from_file_location("retail_mesh", HERE.parents[1] / "client-audit/render/verify_retail.py")
mesh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mesh)


def inputs(pak, work):
    models, digests = {}, {}
    with ZipFile(pak) as stream:
        names = {n.lower(): n for n in stream.namelist()}
        def read(key, extract):
            data = stream.read(names[key.lower()])
            digests[key] = sha256(data).hexdigest()
            if extract:
                dest = work / key
                dest.parent.mkdir(exist_ok=True)
                dest.write_bytes(data)
            return data

        for model in MODELS:
            data = read("xmodel/" + model, True)
            assert struct.unpack_from("<H", data)[0] == 14
            offset = 26
            levels = []
            for lod in range(3):
                band = struct.unpack_from("<f", data, offset)[0]
                end = data.index(0, offset + 4)
                name = data[offset + 4:end].decode("ascii")
                offset = end + 1
                if not name:
                    continue
                parts_name = "xmodelparts/" + name
                parts = read(parts_name, lod == 0) if parts_name.lower() in names else None
                geometry = read("xmodelsurfs/" + name, True)
                bones = None
                if parts is not None:
                    version, nonroots, roots = struct.unpack_from("<3H", parts)
                    assert version == 14
                    bones = nonroots + roots
                vertices, triangles, influences = mesh.mesh_counts(geometry)
                levels.append(dict(index=lod, threshold=band, name=name, same_name_parts_bones=bones,
                                   vertices=vertices, triangles=triangles, influences=influences))
            models[model] = levels
    return models, digests


def result(log, models, digests):
    cases = json.loads((HERE.parents[1] / "native-actor-runtime/stage-4/visual/cases.json").read_text())["cases"]
    poses, mesh_rows = [], []
    for line in log.splitlines():
        if line.startswith("mesh "):
            row, part, level, surfaces, vertices, influences, max_bone, bones = map(int, line.split()[1:])
            mesh_rows.append(dict(case=cases[row]["name"], part=part, lod=level, surfaces=surfaces,
                                  vertices=vertices, influences=influences, max_bone=max_bone,
                                  base_skeleton_bones=bones))
            continue
        if not line.startswith("pose "):
            continue
        row, actor, vertices, escaped = map(int, line.split()[1:5])
        vals = list(map(float, line.split()[5:]))
        assert len(vals) == 24 and row == len(poses) and actor == cases[row]["owner"]
        poses.append(dict(case=cases[row]["name"], actor=actor, vertices=vertices, outside_file=escaped,
                          file=vals[:6], legacy=vals[6:12], exact=vals[12:18],
                          origin=vals[18:21], angles=vals[21:24]))
    assert len(poses) == 6 and len(mesh_rows) == 24
    return dict(poses_sha256=POSE_HASH, input_files=digests, models=models, poses=poses,
                total_vertices=sum(r["vertices"] for r in poses), outside_legacy=0,
                outside_file=sum(r["outside_file"] for r in poses), alternate_meshes=mesh_rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("poses", type=Path)
    ap.add_argument("pak", type=Path)
    ap.add_argument("--check", type=Path, help="compare the complete result with the published JSON")
    args = ap.parse_args()
    poses = args.poses.resolve()
    assert sha256(poses.read_bytes()).hexdigest() == POSE_HASH
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        models, digests = inputs(args.pak, work)
        exe = work / "bounds.exe"
        cmd = ["cl", "/nologo", "/std:c11", "/O2", "/MT", "/D_CRT_SECURE_NO_WARNINGS",
               "/I" + str(ROOT / "src/renderer"), str(HERE / "bounds_replay.c"), "/Fe" + str(exe),
               "/link", "/STACK:16777216"]
        subprocess.run(cmd, cwd=work, check=True, stdout=subprocess.PIPE)
        run = subprocess.run([str(exe), str(poses), "--lod-meshes"], cwd=work, check=True, capture_output=True, text=True)
        observed = result(run.stdout, models, digests)
    if args.check:
        assert observed == json.loads(args.check.read_text()), "bounds result differs"
    print(json.dumps(observed, indent=2))


if __name__ == "__main__":
    main()
