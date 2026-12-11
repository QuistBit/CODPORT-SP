"""Build the opt-in PCM-sink ENGINE with the pinned shipped link inputs."""
from pathlib import Path
import json
import os
import runpy
import shutil
import sys
import types

ROOT=Path.cwd()
WORK=Path(__file__).resolve().parent
BASE=ROOT/"build/native-game-runtime/delivery-fa1c2ac/windows-x86"
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
OUT=WORK/"engine-pcm"
if OUT.exists():
    raise RuntimeError(f"Choose a fresh diagnostic build: {OUT}")
os.environ["CODPORT_PROPOSAL_ROOT"]=str(ROOT)
sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:{})
common=runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"))
common["msvc_environment"]()
builder=runpy.run_path(str(DOCS/"iteration-0101/build_proposal_game.py"))
run=builder["run"]
tree=shutil.copytree(BASE/"obj/inputs", OUT/"inputs")
files=(
    ("src/win32/win_snd.c", "win_snd.obj"),
    ("src/client/snd_dma.c", "snd_dma.obj"),
)
for path in (*[source for source,_ in files], "src/client/snd_cod1_voice.inc"):
    assert (BASE/"obj/inputs"/path).read_bytes() == (ROOT/path).read_bytes(),path


def change(path, old, new):
    p=tree/path
    text=p.read_text(encoding="utf-8")
    assert text.count(old)==1,(path,old)
    p.write_text(text.replace(old,new),encoding="utf-8",newline="\n")


win=files[0][0]
(tree/"src/win32/e0331_pcm.inc").write_bytes((WORK/"e0331_pcm.inc").read_bytes())
change(win, '#include "win_local.h"', '#include "win_local.h"\n#include <stdint.h>')
change(win, "static HINSTANCE hInstDS;", 'static HINSTANCE hInstDS;\n#include "e0331_pcm.inc"')
for function, branch in (
    ("qboolean SNDDMA_Init( void )", 'if (Cvar_VariableIntegerValue("s_e0331Pcm") == 1) return E0331PcmInit();'),
    ("void SNDDMA_Shutdown( void )", "if (e0331Sink) { E0331PcmShutdown(); return; }"),
    ("int SNDDMA_GetDMAPos( void )", "if (e0331Sink) return E0331PcmCursor();"),
    ("void SNDDMA_BeginPainting( void )", "if (e0331Sink) { E0331PcmBegin(); return; }"),
    ("void SNDDMA_Submit( void )", "if (e0331Sink) { E0331PcmSubmit(); return; }"),
    ("void SNDDMA_Activate( void )", "if (e0331Sink) return;"),
):
    after = function + " {"
    change(win, after, after + "\n\t" + branch)
voice="src/client/snd_cod1_voice.inc"
change(voice, 'scvResults[r.packet.sound.entity].status=1;',
    '''scvResults[r.packet.sound.entity].status=1;
 if(Cvar_VariableIntegerValue("s_e0331Pcm")==1)
  Com_Printf("[E0331 ENGINE_START] owner=%u generation=%u sequence=%llu frames=%u rate=%d duration=%d clock=%d\\n",
   r.packet.sound.entity,r.packet.generation,(unsigned long long)r.packet.sound.sequence,
   pcm.frames,rate,duration,s_soundtime);''')
change(voice, 'if(SCV_Close(i))scvResults[id.entity].status=0;',
    '''if(SCV_Close(i)){
  scvResults[id.entity].status=0;
  if(Cvar_VariableIntegerValue("s_e0331Pcm")==1)
   Com_Printf("[E0331 ENGINE_DRAIN] owner=%u generation=%u sequence=%llu clock=%d\\n",
    (unsigned)id.entity,(unsigned)id.generation,(unsigned long long)id.sequence,s_soundtime);
 }''')
recipe=json.loads((ROOT/"tools/windows-x86.json").read_text())["wolf"]
group=next(g for g in recipe["compile"] if files[0][0] in g["sources"])
assert files[1][0] in group["sources"]
objdir=OUT/"obj"
objdir.mkdir()
dep=objdir/"dependencies"
dep.mkdir()
flags=[str(tree/f[2:]) if f.startswith("/I") else f for f in group["flags"]]
run("cl.exe",flags+["/sourceDependencies",str(dep)]+[str(tree/p) for p,_ in files],objdir,"compile")
def base_object(path):
    name=Path(path).stem+".obj"
    if name in {name for _,name in files}:
        return objdir/name
    return BASE/"obj/wolf"/name
flags=[]
for flag in recipe["link"]:
    if flag=="@objects":
        flags.extend(str(base_object(path)) for path in recipe["objects"])
    elif flag.startswith("@"):
        flags.append(str(BASE/"obj"/flag[1:]/(flag[1:]+".lib")))
    else:
        flags.append(flag)
(OUT/"bin").mkdir()
run("link.exe",flags+["/OUT:"+str(OUT/"bin/WolfSP.exe")],objdir,"link")
