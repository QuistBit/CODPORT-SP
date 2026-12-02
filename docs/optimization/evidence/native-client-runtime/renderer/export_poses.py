"""Export full float32 transforms from the existing CGAME numeric replay (Windows x86)."""
import argparse
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools/tests"))
import run_shared_dobj_visual_pairs as pairs


def export(work, production, main, dest):
    # The upstream builder appends its sibling include to a private cg_ents.c.
    # Stage the same includes and read the render value immediately after its
    # existing bytewise assertion. No installed binaries are modified.
    includes = work / "fixture"
    includes.mkdir()
    for source in (ROOT / "tools/tests").glob("shared_dobj_*.inc"):
        shutil.copyfile(source, includes / source.name)
    source = includes / "shared_dobj_visual_pairs.inc"
    text = source.read_text()
    marker = "CHECK(!memcmp(dense,pool,sizeof(*dense)));CHECK(frame.h[6]==511);"
    assert text.count(marker) == 1
    emit = r"""
        {
            FILE *out=fopen("poses.bin",i?"ab":"wb");
            unsigned h[4]={0x31444e42u,i,dense->ownerNum,dense->boneCount};
            CHECK(out && fwrite(h,sizeof(h),1,out)==1);
            CHECK(fwrite(dense->origin,sizeof(float),3,out)==3);
            CHECK(fwrite(dense->baseAngles,sizeof(float),3,out)==3);
            for(j=0;j<h[3];++j){
                CHECK(fwrite(dense->q[j],sizeof(float),4,out)==4);
                CHECK(fwrite(dense->p[j],sizeof(float),3,out)==3);
            }
            CHECK(fclose(out)==0);
        }
"""
    source.write_text(text.replace(marker, marker + emit))
    old = pairs.__file__
    try:
        pairs.__file__ = str(includes / Path(old).name)
        exe = pairs.build(work, production)
    finally:
        pairs.__file__ = old
    sample = ROOT / "docs/optimization/evidence/native-actor-runtime/stage-4/visual/pairs.bin"
    pairs.replay(work, exe, main, sample, None, None)
    shutil.copyfile(work / "poses.bin", dest)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("production", type=Path)
    ap.add_argument("main", type=Path)
    ap.add_argument("dest", type=Path)
    ap.add_argument("--scratch", type=Path, help="keep the private build and compile diagnostics")
    args = ap.parse_args()
    if args.scratch:
        args.scratch.mkdir(exist_ok=False)
        export(args.scratch.resolve(), args.production.resolve(), args.main.resolve(), args.dest)
    else:
        with tempfile.TemporaryDirectory() as folder:
            export(Path(folder), args.production.resolve(), args.main.resolve(), args.dest)
