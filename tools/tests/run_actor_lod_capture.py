"""MSVC x86 component for per-part mesh selection, ownership and worker skinning."""
import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EVIDENCE = ROOT / "docs/optimization/evidence/native-client-runtime/renderer"
spec = importlib.util.spec_from_file_location("bounds", EVIDENCE / "run_bounds.py")
bounds = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bounds)


def replace(source, old, new):
    assert source.count(old) == 1, old
    return source.replace(old, new)


def run(poses, pak):
    assert sha256(poses.read_bytes()).hexdigest() == bounds.POSE_HASH
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        models, inputs = bounds.inputs(pak,work)
        src = (EVIDENCE/"bounds_replay.c").read_text()
        src = "#define C1AA14_PARALLEL 1\n" + src
        src = replace(src, "int main(int argc", (HERE/"actor_lod_capture.inc").read_text()+"\nint main(int argc")
        src = replace(src, "REQUIRE(C1AA14_Seal(r,&seal));","LoadAlternates(r); REQUIRE(C1AA14_Seal(r,&seal));")
        src = replace(src, "VerifyPrivate(&seal", "ExerciseLevels(r,&seal,bones,header[3]); VerifyPrivate(&seal")
        src = replace(src, "fclose(poses);return 0;", '''fclose(poses);
        {c1jStatus status;C1J_Status(&status);printf("jobs %llu %llu\\n",status.batches,status.workerChunks);
         REQUIRE(status.batches>0);C1J_Shutdown();}return 0;''')
        (work/"fixture.c").write_text(src)
        cmd = ["cl","/nologo","/std:c11","/O2","/MT","/fp:precise","/D_CRT_SECURE_NO_WARNINGS",
               "/I"+str(ROOT/"src/renderer"),"/I"+str(ROOT/"src/qcommon"),"fixture.c","/link","/STACK:16777216"]
        subprocess.run(cmd, cwd=work, check=True)
        log = subprocess.check_output([str(work/"fixture.exe"),str(poses),"--lod-meshes"],cwd=work,text=True)
        observed = bounds.result(log,models,inputs)
        assert observed == json.loads((EVIDENCE/"bounds.json").read_text())
        print(next(line for line in log.splitlines() if line.startswith("jobs ")))
        print("PASS 36 mixed/hidden/base selections, serial/raw vs worker/sealed; original six LOD0 results matched.")
        registry = cmd[:]
        registry[registry.index("fixture.c")] = str(HERE/"actor_lod_registration.c")
        registry.insert(1,"/DWIN32")
        subprocess.run(registry,cwd=work,check=True)
        subprocess.run([str(work/"actor_lod_registration.exe")],cwd=work,check=True)


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("poses",type=Path)
    ap.add_argument("pak",type=Path)
    args=ap.parse_args()
    run(args.poses.resolve(),args.pak.resolve())
