from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0452')
s=w.parent/'iteration-0449/candidate-src/src'
def data(path):return (s/path).read_bytes().replace(b'\r\n',b'\n')
def piece(text,start,end):
    a=text.index(start)
    return text[a:text.index(end,a+len(start))]
def body(text,start):return piece(text,start,b'\n}')+b'\n}'
def emit(name,pieces):
    code=b'\n'.join(pieces)+b'\n'
    if __name__=='verify':assert (w/name).read_bytes()==code
    else:(w/name).write_bytes(code)
def struct_decl(text,tag):
    at=text.index(tag)
    return text[text.rindex(b'typedef struct',0,at):at+len(tag)]
raw=data('qcommon/cm_v59.c')
local=data('qcommon/cm_local.h')
emit('world.inc',[struct_decl(local,b'} sphere_t;'),
    piece(local,b'#define BOX_MODEL_HANDLE',b'\n'),
    body(raw,b'int CM_V59SurfaceFlags('),body(raw,b'static qboolean CM_TraceV59Internal('),
    body(raw,b'qboolean CM_TraceV59('),body(raw,b'qboolean CM_Cod1NativeWorldTrace(')])
sv=data('server/sv_world.c')
sc=data('server/sv_cod1_spatial.inc')
cg=data('cgame/cg_predict.c')
model=next(x.read_bytes().replace(b'\r\n',b'\n') for x in (s/'server').glob('*.inc') if b'static int CS_ModelLaneCurrent(int slot) {' in x.read_bytes())
emit('types.inc',[struct_decl(sv,b'} worldSector_t;'),struct_decl(sv,b'} moveclip_t;'),struct_decl(sc,b'} cod1SpatialActorState_t;'),
    struct_decl(sc,b'} cod1SpatialArea_t;')])
emit('raw.inc',[body(sc,start) for start in [b'static int CS_TableReady(',b'static int CS_Finite(',b'static int CS_Bounds(',
    b'static int CS_Passes(',b'static int CS_KeyEqual(',b'static int CS_StateValid(']]+
    [body(model,b'static int CS_ModelLaneCurrent(int slot) {')]+
    [body(sc,start) for start in [b'static int CS_Contents(',b'static int CS_Area_r(',b'static int CS_Ignored(',
    b'static int CS_TraceValid(',b'static int CS_PointMissesArea(',b'static int CS_TargetTrace(',
    b'static int CS_QueryTrace(',b'int SV_Cod1SpatialCapsuleTrace(']])
emit('legacy.inc',[body(sv,b'clipHandle_t SV_ClipHandleForEntity('),body(sv,b'void SV_ClipMoveToEntities('),body(sv,b'void SV_Trace(')])
clip=body(cg,b'static void CG_ClipMoveToEntities(')
spot=b'// encoded bbox'
assert clip.count(spot)==1
# Adapt the actual clip loop and retain its per-side solid merge and
# early-out. Failure cannot publish a partially clipped hit.
typed=clip.replace(b'static void CG_ClipMoveToEntities(',b'static int CG_ClipProfile(')
typed=typed.replace(b'trace_t *tr ) {',b'''trace_t *out, int (*resolve)(const entityState_t *) ) {
    trace_t pending=*out;
    trace_t *tr=&pending;''')
assert typed.count(b'return;')==1 and typed.count(b'trace_t pending=')==1
typed=typed.replace(b'return;',b'break;')
typed=typed.replace(spot,b'''int admitted=BG_Cod1PackedContact(ent,mask,resolve);
            if(admitted<0)return 0;
            if(!admitted)continue;
            '''+spot)
emit('clip.inc',[clip,typed[:-1]+b'    *out=pending;\n    return 1;\n}'])
lines=[]
for k,r in enumerate(json.loads((w/'original.json').read_bytes())):
    x=r['inputs']
    lines.append('beginCase('+','.join(map(str,[k,x.get('query',0x2810011),x.get('skip',7),x.get('owner',2047),x.get('world_hit',1)]))+');')
    for t in r['targets']:lines.append('target('+','.join(map(str,t))+');')
    lines.append('runCase();')
emit('rows.inc',['\n'.join(lines).encode()])
