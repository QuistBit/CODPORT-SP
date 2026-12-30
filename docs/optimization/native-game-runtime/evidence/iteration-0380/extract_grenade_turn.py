"""Capture the GAME entity cursor, missile entry and both native phase bodies."""
from pathlib import Path
import re
w=Path(__file__).resolve().parent
game=w/"candidate-src/src/game"
main=game/"g_main.c"
entity=game/"gsc_host/g_cod1_entity_host.c"
missile=game/"g_missile.c"
forecast=game/"g_cod1_native_grenade_forecast.inc"
terminal=game/"g_cod1_native_grenade_terminal.inc"
step=game/"g_cod1_native_grenade_step.inc"

def read(p):
    return p.read_bytes().replace(b"\r\n",b"\n").decode("latin1")

def extract(path,name):
    text=read(path)
    a=text.index(name)
    start=text.index("{",a)
    depth=0
    for token in re.finditer(r'/\*.*?\*/|//[^\n]*|"(?:(?:\\.)|[^"\\])*"|[{}]',text[start:],re.S):
        if token[0]=="{":
            depth+=1
        elif token[0]=="}":
            depth-=1
            if depth==0:
                return text[a:start+token.end()]
    raise ValueError(name)

s=read(main)
t=read(terminal)
f=read(forecast)
parts=[
    extract(entity,"uint64_t G_Cod1EntityMapEpoch("),
    extract(entity,"int G_Cod1EntitySameAllocation("),
    extract(entity,"int G_Cod1EntityCapture("),
    extract(game/"g_spawn.c","qboolean G_Cod1MapEntities("),
    extract(game/"q_math.c","int VectorCompare("),
    s[s.index("enum { G_FRAME_CLOSED,"):s.index("void G_ShutdownGame( int restart );")],
    f[f.index("typedef struct {\n    GscEntityRef ref,launcher;"):f.index("int G_Cod1NativeGrenadeStorageProtected(")],
    t[t.index("typedef struct {"):t.index("static int NativeGrenadeTerminalCurrent(")],
    extract(main,"static int G_OpenFrame(int levelTime) {"),
    s[s.index("struct cod1NativeGrenadeTurn {"):s.index("#endif\n\nstatic void G_RunFrameEntity(")],
    extract(forecast,"static C1GrenadeForecastOwner *NativeGrenadeForecastOwner("),
    extract(forecast,"static int NativeGrenadeRegistered("),
    extract(forecast,"int G_Cod1NativeGrenadeFrameRef("),
    extract(forecast,"static void NativeGrenadeRegister("),
    extract(forecast,"static void NativeGrenadeRecordLauncher("),
    extract(forecast,"static C1GrenadeForecastOwner *NativeGrenadeObservationOwner("),
    extract(forecast,"int G_Cod1NativeGrenadeNotifyObservers("),
    extract(terminal,"static int NativeGrenadeTerminalCurrent("),
    extract(terminal,"static int NativeGrenadeLauncherCurrent("),
    "static int NativeGrenadeStep(cod1GrenadeTerminal_t*);",
    extract(step,"int G_Cod1NativeGrenadeFlightStep("),
    extract(missile,"void G_RunMissile( gentity_t *ent ) {"),
    extract(main,"static void G_RunFrameEntity("),
    extract(main,"static int G_RunFrameSliceImpl("),
]
(w/"grenade_turn_bodies.inc").write_text("\n\n".join(parts)+"\n",encoding="utf-8",newline="\n")
