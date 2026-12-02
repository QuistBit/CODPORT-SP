"""Install a comparison with a149786 into a separate Stage 1 source copy."""
from pathlib import Path
import argparse
import re
import subprocess

KIT = Path(__file__).resolve().parent
ROOT = KIT.parents[2]
HOST = Path("src/game/gsc_host")
BASE = "a149786"


def old(path):
    return subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:{path.as_posix()}"]).decode("latin1").replace("\r\n", "\n")


def edit(path, before, after):
    data = path.read_bytes().decode("latin1").replace("\r\n", "\n")
    if data.count(before) != 1:
        raise ValueError(f"{path}: expected one occurrence of {before!r}")
    path.write_bytes(data.replace(before, after).encode("latin1"))


def function(source, name):
    m = re.search(r"^(?:static )?int " + name + r"\([^{]+{", source, re.M)
    if not m:
        raise ValueError(name)
    # These archived functions have no column-zero nested closing braces.
    return source[m.start():source.index("\n}", m.end()) + 2]


def install(copy, native=False):
    copy = copy.resolve()
    if (copy / "src").resolve() == (ROOT / "src").resolve():
        raise ValueError("Use an isolated checkout")
    directory = copy / HOST
    archive = copy / "src/qcommon/shadow_a149786"
    archive.mkdir()
    for name in ("cod1_actor_frame_weights14.h", "cod1_actor_generic_clock14.h"):
        source = old(Path("src/qcommon") / name)
        source = re.sub(r'#include "([^"]+)"', r'#include "../\1"', source)
        (archive / name).write_bytes(source.encode("latin1"))
    # Compile reference kernels in an independent C translation unit. The normal
    # game recipe already links g_team.obj; no new entry point is registered.
    with (copy / "src/game/g_team.c").open("ab") as f:
        f.write(b'''
#include "../qcommon/shadow_a149786/cod1_actor_frame_weights14.h"
#include "../qcommon/shadow_a149786/cod1_actor_generic_clock14.h"
int ShadowOldWeights(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,float dt){
 return C1AFW601_Private(d,n,count,dt);
}
int ShadowOldClock(const c1agt14Definition_t*d,c1atl14Node_t*n,c1afl14State_t*f,
 const c1agf14Topology_t*t,const c1anm14Metadata_t*const*m,const float*frequency,float dt,
 int owner,int notify,c1agc14Step_t*out,const c1agc46Ranges_t*ranges){
 return C1AGC14_AdvanceDisposablePrepared(d,n,f,t,m,frequency,dt,owner,notify,out,ranges);
}
''')
    names = ("g_cod1_actor_face_frame.inc", "g_cod1_actor_scripted_frame.inc", "g_cod1_actor_locomotion_resources.inc")
    face, script, loco = (old(HOST / name) for name in names)
    reference = []
    rename = {"ActorFaceFrameAdvanceNode": "ShadowOldLeaf", "ActorLocomotionFrameAdvance": "ShadowOldLoco",
              "ActorScriptedFrameAdvance": "ShadowOldScript"}
    for source, name in ((face, "ActorFaceFrameAdvanceNode"), (script, "ActorScriptedFrameAdvance"),
                         (loco, "ActorLocomotionFrameAdvance")):
        body = function(source, name)
        for a, b in rename.items():
            body = body.replace(a, b)
        body = body.replace("ActorLocomotionKernel46(r,dt,step)", "ShadowOldClock(cod1GenericDefinitions,r->nodes,"
                            "r->notify->flags,&cod1LocoResources.topology,cod1LocoResources.metadata,"
                            "cod1LocoResources.frequency,dt,1,1,step,&cod1LocoResources.metadataRanges)")
        if native:
            body = body.replace("cod1LocoResources.topology", "cod1GenericTopology")
        reference.append(body)
    step = function(face, "G_Cod1ActorFaceFrameStep")
    numeric = step[step.index(" next=c->frame;"):step.index(" done:ActorFaceFrameLeave(c);")]
    for a, b in rename.items():
        numeric = numeric.replace(a, b)
    numeric = numeric.replace("&c->stage", "r").replace("c->stage.", "r->")
    numeric = numeric.replace("ActorFaceFrameCommit(c,&next)", "(*result=next,1)")
    reference.append("""static int ShadowOldStep(C1FaceFrameCall*c,C1GARecord*r,float dt,C1FaceFrame*result,int*resume){
 C1FaceFrame next;c1anc14Step_t step,other;unsigned i,j,lead=0;int ok=0;
 int now=c->now;uint64_t generation=c->frame.frame;
""" + numeric + "\n done:return ok;\n}")
    ref_api = """
extern int ShadowOldWeights(const c1agt14Definition_t*,c1atl14Node_t*,unsigned,float);
extern int ShadowOldClock(const c1agt14Definition_t*,c1atl14Node_t*,c1afl14State_t*,const c1agf14Topology_t*,
 const c1anm14Metadata_t*const*,const float*,float,int,int,c1agc14Step_t*,const c1agc46Ranges_t*);
"""
    (directory / "shadow_old.inc").write_text(ref_api + "\n".join(reference), encoding="latin1")
    (directory / "shadow_host.inc").write_bytes((KIT / "same_input_host.inc").read_bytes())
    with (directory / names[1]).open("ab") as f:
        f.write(b'\n#include "shadow_old.inc"\n#include "shadow_host.inc"\n')
    path = directory / names[0]
    anchor = "static int ActorXAnimFrameCommit(" if native else "static int ActorFaceClockCommit("
    edit(path, anchor, """static void ShadowPrepare(C1FaceFrameCall*,const C1FaceFrame*,int);
static void ShadowCheck(C1FaceFrameCall*,const C1FaceFrame*,const C1GARecord*);
static void ShadowResume(C1FaceFrameCall*,int);
static void ShadowReceipt(C1FaceFrameCall*,unsigned,const cod1ActorFaceNote_t*,int);
""" + anchor)
    if native:
        edit(path, " previous=r->tick;", " ShadowPrepare(c,next,next->tick);\n previous=r->tick;")
        edit(path, " ActorXAnimFrameMirror(r,tx,1);",
             " ActorXAnimFrameMirror(r,tx,1);\n ShadowCheck(c,next,r);")
        edit(path, "  if(ok)*resume=next.done?0:1;",
             "  if(ok){*resume=next.done?0:1;ShadowResume(c,*resume);}")
        edit(path, "  accepted=deliver(ctx,&packet);", "  accepted=deliver(ctx,&packet);\n  ShadowReceipt(c,i,&copy,accepted);")
        # Sparse Begin can retire a row once both clock banks release it.
        # The dense oracle can keep the old phase/rate on that absent ordinal.
        # Normalize only absent + unregistered rows. A later activation must
        # match independently on the first same-input step that sees it.
        shadow = directory / "shadow_host.inc"
        edit(shadow, "    if (!shadow.accepted ||", """    for (i=0;i<C1GA_COUNT;i++) {
        if (!C1XAnimRead(c->xanim,i) && !shadow.nodes[i].currentWeight &&
            !shadow.nodes[i].goalWeight && !shadow.notify.flags[i].token &&
            !owner->nodes[i].currentWeight && !owner->nodes[i].goalWeight &&
            !owner->notify->flags[i].token) {
            shadow.nodes[i]=owner->nodes[i];
            shadow.notify.flags[i]=owner->notify->flags[i];
        }
    }
    if (!shadow.accepted ||""")
        return
    edit(path, " oldTick=owner->tick;", " ShadowPrepare(c,next,tick);\n oldTick=owner->tick;")
    edit(path, " ActorFaceFramePublish(c,next);\n return 1;\n}\nint G_Cod1ActorFaceFrameBegin",
         " ShadowCheck(c,next,owner);\n ActorFaceFramePublish(c,next);\n return 1;\n}\nint G_Cod1ActorFaceFrameBegin")
    edit(path, " done:C1ClockDispose(&changes);ActorFaceFrameLeave(c);return ok;\n}\nstatic void ActorFaceFramePoison",
         " done:if(ok)ShadowResume(c,*resume);C1ClockDispose(&changes);ActorFaceFrameLeave(c);return ok;\n}\nstatic void ActorFaceFramePoison")
    edit(path, "  accepted=deliver(ctx,&packet);", "  accepted=deliver(ctx,&packet);\n  ShadowReceipt(c,i,&copy,accepted);")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("isolated_source_copy", type=Path)
    ap.add_argument("--native", action="store_true", help="compare sparse live clocks and event packets")
    options = ap.parse_args()
    install(options.isolated_source_copy, options.native)
