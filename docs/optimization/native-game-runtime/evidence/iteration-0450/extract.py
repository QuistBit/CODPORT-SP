from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0450')
prev=w.parent/'iteration-0449'
s=prev/'candidate-src/src'
ev=Path('docs/optimization/native-game-runtime/evidence')
def src(path):return (s/path).read_bytes()
def piece(data,start,end):
    a=data.index(start)
    return data[a:data.index(end,a)]
def body(data,start):return piece(data,start,b'\n}')+b'\n}'
def emit(name,pieces):
    data=b'\n'.join(pieces)+b'\n'
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
def sub(data,old,new,n=1):
    assert data.count(old)==n,old
    return data.replace(old,new)
def enum(path,tail):
    d=src(path)
    a=d.index(tail)
    return d[d.rindex(b'typedef enum {',0,a):a+len(tail)]
sv=src('server/sv_world.c')
at=sv.index(b'} moveclip_t;')
emit('imports.inc',[enum('game/g_public.h',b'} gameImport_t;'),enum('cgame/cg_public.h',b'} cgameImport_t;'),
    sv[sv.rindex(b'typedef struct {',0,at):at+len(b'} moveclip_t;')]])
emit('server.inc',[body(sv,b'void SV_Trace( trace_t *results,')])
emit('dispatch.inc',[piece(src('server/sv_game.c'),b'case G_TRACECAPSULE:',b'case G_POINT_CONTENTS:'),
                     piece(src('client/cl_cgame.c'),b'case CG_CM_CAPSULETRACE:',b'case CG_CM_TRANSFORMEDCAPSULETRACE:')])
emit('wrappers.inc',[body(src('game/g_syscalls.c'),b'void trap_TraceCapsule('),
    body(src('cgame/cg_syscalls.c'),b'void    trap_CM_CapsuleTrace('),
    body(src('cgame/cg_predict.c'),b'void    CG_TraceCapsule(')])
assert b'pm.trace = trap_TraceCapsule;' in src('game/g_active.c')
assert b'cg_pmove.trace = CG_TraceCapsule;' in src('cgame/cg_predict.c')
turn=(prev/'bg_cod1_prone_turn.h').read_bytes()
geo=turn.split(b'/* Called after command')[0].replace(b'#include "bg_cod1_link_cmd.h"',b'')
geo=geo[:geo.index(b'/* Both boxes')]+geo[geo.index(b'static int C1PT_Support'):]
emit('geometry.inc',[geo,b'#endif'])
# Explicitly pass local history and the native profile. Never patch the
# shared movement mask or reinterpret an arbitrary legacy world as v59.
st=src('game/bg_cod1_stance_move.h')
st=sub(st,b'pmove_t*m){',b'pmove_t*m,cod1ProneOrientation_t *pose,int playerMask){')
st=sub(st,b'pmove_t *m,float top)',b'pmove_t *m,float top,int playerMask)')
st=sub(st,b'm->tracemask);',b'BG_Cod1HullMask(playerMask));')
for k in (b'want',b'1'):
    st=sub(st,b'BG_Cod1Fits(m,feet+height['+k+b'])',b'BG_Cod1Fits(m,feet+height['+k+b'],playerMask)')
marker=b' if(want<old &&'
st=sub(st,marker,b''' if(want==2 && old!=2 && !s->aiChar && s->stats[STAT_HEALTH]>0 &&
    !s->persistant[PERS_HWEAPON_USE] && (m->cmd.wbuttons&WBUTTON_COD1_STANCE)){
  if(!pose || !C1PT_Ground(m,pose,s->viewangles[YAW],COD1_SUPPORT_MASK)){
   Com_Error(ERR_DROP,"Invalid player stance support");
   return qfalse;
  }
 }
'''+marker)
emit('stance.inc',[st])
p=src('game/bg_cod1_prone_pitch.h')
p=sub(p,b'Initialise(int wasProne)',b'Initialise(int wasProne,int playerMask)')
p=sub(p,b'pm->tracemask);',b'BG_Cod1HullMask(playerMask));',3)
emit('pitch.inc',[p])
duck=body(src('game/bg_pmove.c'),b'static void PM_CheckDuck( void ) {')
duck=sub(duck,b'PM_CheckDuck( void )',b'PM_CheckDuck(cod1ProneOrientation_t *pose,int playerMask)')
duck=sub(duck,b'BG_Cod1CheckStance(pm)',b'BG_Cod1CheckStance(pm,pose,playerMask)')
emit('move.inc',[body(src('game/bg_misc.c'),b'void BG_AddPredictableEventToPlayerstate( int newEvent,'),duck])
rows=json.loads((ev/'iteration-0449/original.json').read_bytes())
lines=[]
for j,row in enumerate(rows+[rows[0]]):
    lines.append('beginSeries('+','.join(map(str,[j,*row['params']]))+');')
    for k,item in enumerate(row['steps']):
        lines.append('step('+','.join(map(str,[k,item['want'],item['yaw'],item['pitch'],*item['normal']]))+');')
emit('cases.inc',['\n'.join(lines).encode()])
linkcmd=(prev/'bg_cod1_link_cmd.h').read_bytes()
emit('linkcmd.inc',[sub(linkcmd,b'ps->clientNum,MASK_PLAYERSOLID',b'ps->clientNum,COD1_PLAYER_MASK')])
emit('angle.inc',[turn[turn.index(b'/* Called after command'):turn.rindex(b'#endif')]])
# Matched 53-bit operation: round direction and amount, then perform
# multiply and origin addition before the next binary32 store.
lean=src('game/bg_cod1_lean.h')
for k,direction in enumerate([b'COD1_LeanMul(cr,sy)',b'COD1_LeanMul(-cr,cy)',b'-sr']):
    v=('point[%d]'%k).encode()
    lean=sub(lean,v+b'=COD1_LeanAdd('+v+b',COD1_LeanMul('+direction+b',amount));',
             v+b'=(float)((double)'+v+b'+(double)('+direction+b')*amount);')
emit('lean.inc',[lean])
