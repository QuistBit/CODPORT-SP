"""Compile the actual overlay capture, tess, offscreen and plane bodies in MSVC x86."""
from argparse import ArgumentParser
import importlib.util
from pathlib import Path
import subprocess
from zipfile import ZipFile
import sys
from hashlib import sha256

here=Path(__file__).resolve().parent
def body(text,key):
    assert text.count(key)==1,key
    start=text.index(key);open_at=text.index("{",start);depth=1
    for i in range(open_at+1,len(text)):
        if text[i]=="{":depth+=1
        if text[i]=="}":depth-=1
        if not depth:return text[start:i+1]
    raise AssertionError(key)

def rep(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

def run(cmd,work):
    result=subprocess.run(list(map(str,cmd)),cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    print(result.stdout.decode(errors="replace"),end="",flush=True)
    result.check_returncode()

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    for name in ["repo","poses","capture","pak","work"]:
        ap.add_argument(name,type=Path)
    a=ap.parse_args()
    for k,p in vars(a).items():setattr(a,k,p.resolve())
    assert sha256(a.capture.read_bytes()).hexdigest()=="5159b45fdfcecaf433722c004a8c716cb7311744424ec98aaf7676705794f303"
    patch=here/"compact-render.patch"
    canonical_patch=patch.read_bytes().replace(b"\r\n",b"\n")
    assert sha256(canonical_patch).hexdigest()=="3da521d9e41b9c72e32e810a821a4a3e6cb484f454f5a19c17b9a61a4d6f6fab"
    a.work.mkdir(parents=True,exist_ok=False)
    archive=a.work/"base.zip"
    run(["git","-C",a.repo,"archive","--format=zip","-o",archive,"ad5a198","src"],a.work)
    with ZipFile(archive) as z:z.extractall(a.work)
    archive.unlink()
    run(["git","init","-q"],a.work)
    apply_input=a.work/"candidate-lf.patch"
    apply_input.write_bytes(canonical_patch)
    run(["git","apply","--check","--whitespace=error-all",apply_input],a.work)
    run(["git","apply",apply_input],a.work)
    live=stock=a.work/"src/renderer"
    out=a.work/"test";out.mkdir()
    run([sys.executable,"-B",here.parent/"measure_layout.py",a.capture,a.pak,out],out)
    a.counts=out/"surface-counts.bin"
    evidence=a.repo/"docs/optimization/evidence/native-client-runtime/renderer"
    spec=importlib.util.spec_from_file_location("bounds",evidence/"run_bounds.py")
    bounds=importlib.util.module_from_spec(spec);spec.loader.exec_module(bounds)
    assert sha256(a.poses.read_bytes()).hexdigest()==bounds.POSE_HASH
    bounds.inputs(a.pak,out)
    flags=["cl","/nologo","/O2","/Ob2","/MT","/Gy","/std:c11","/fp:precise","/DWIN32","/D_CRT_SECURE_NO_WARNINGS","/I"+str(live),"/I"+str(stock),"/I"+str(stock.parent/"qcommon")]
    bounds_src=(evidence/"bounds_replay.c").read_text()
    actual=(live/"tr_cod1_turret_actor_submission.inc").read_text().split("/* Scene-owned")[0]
    captures=(a.repo/"tools/tests/actor_lod_capture.inc").read_text().split("static void CheckLevel")[0]
    glue='''#define C1AA14_PARALLEL 1
#include "tr_local.h"
#include "tr_cod1_turret_actor.h"
trGlobals_t tr;
backEndData_t *backEndData[SMP_FRAMES];
cnsArena_t cod1ActorSkinScratch;
model_t *R_GetModelByHandle(qhandle_t model){return tr.models[model];}
'''
    src=rep(bounds_src,"int main(int argc",captures+(here/"capture-check.inc").read_text()+"\nint main(int argc")
    src=rep(src," REQUIRE(C1AA14_Seal(r,&seal));"," LoadAlternates(r); REQUIRE(C1AA14_Seal(r,&seal));")
    src=rep(src,"free(arena.data);C1AA14_Unseal(&seal);","free(arena.data);TestPublish(r,&seal,bones,header[3]);C1AA14_Unseal(&seal);")
    src=rep(src,"fclose(poses);return 0;",'''fclose(poses);
    {c1jStatus status;C1J_Status(&status);REQUIRE(status.batches>0);printf("capture pairs=%u failed=%u preserved=%u surfaces=%u jobs=%llu workerChunks=%llu compactBytes=%zu rawBytes=%zu\\n",successful,failed,preserved,checkedSurfaces,status.batches,status.workerChunks,compactBytes,rawBytes);C1J_Shutdown();}return 0;''')
    (out/"capture.c").write_text(glue+actual+src)
    run([*flags,"capture.c","/link","/OPT:REF","/STACK:16777216"],out)
    run([out/"capture.exe",a.poses],out)
    s=(live/"tr_surface.c").read_text()
    m=(live/"tr_main.c").read_text()
    functions=[body(s,key) for key in ["void RB_CheckOverflow( int verts,", "static qboolean RB_Cod1PrepareTriangleLighting(", "static void RB_Cod1TrackModelDiffuse(", "static void RB_Cod1TriangleColor(", "void RB_SurfaceTriangles( srfTriangles_t *", "static void RB_SurfaceCod1ActorGeometry("]]
    functions += [body(m,key) for key in ["void R_PlaneForSurface( surfaceType_t *","static qboolean SurfIsOffscreen( const drawSurf_t *"]]
    assert "rb_surfaceTable[ *drawSurf->surface ]( drawSurf->surface )" in functions[-1]
    assert "RB_SurfaceCod1ActorGeometry" in s[s.index("void( *rb_surfaceTable"):].split("};")[0]
    (out/"backend.c").write_text((here/"backend-glue.inc").read_text()+"\n"+"\n".join(functions)+"\n"+(here/"backend-check.inc").read_text())
    run([*flags,"backend.c",stock.parent/"game/q_math.c","/link","/OPT:REF","/STACK:16777216"],out)
    run([out/"backend.exe",a.capture,a.counts],out)
