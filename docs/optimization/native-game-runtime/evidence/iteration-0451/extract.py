from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0451')
root=Path('docs/optimization/native-game-runtime/evidence')
bg=(w.parent/'iteration-0449/candidate-src/src/game/bg_pmove.c').read_bytes().replace(b'\r\n',b'\n')
def emit(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
def part(b,start,stop):
    assert b.count(start)==1,start
    k=b.index(start)
    return b[k:b.index(stop,k+len(start))]
single=part(bg,b'void PmoveSingle( pmove_t *pmove ) {',b'int Pmove( pmove_t *pmove ) {')
outer=bg[bg.index(b'int Pmove( pmove_t *pmove ) {'):]
# Use the port's actual duration, direction and timer statements. The
# linked path does not own the other animation timers bundled by RTCW.
timer=part(bg,b'static void PM_DropTimers( void ) {',b'// drop animation counter')
emit('timer.inc',timer.replace(b'PM_DropTimers',b'PM_Cod1LinkTimer').rstrip()+b'\n}\n')
motion=part(single,b'// clear all pmove local vars',b'// update the viewangles')
assert motion.count(b'pml.msec * 0.001;')==1
emit('motion.inc',motion.replace(b'pml.msec * 0.001;',b'pml.msec * 0.001f;').strip()+b'\n')
emit('direction.inc',part(single,b'AngleVectors( pm->ps->viewangles, pml.forward',b'if ( pm->ps->pm_type >= PM_DEAD').strip()+b'\n')
held=part(outer,b'if ( pmove->ps->pm_flags & PMF_IGNORE_INPUT )',b'// done.')
emit('held.inc',held.strip()+b'\n')
# Bound the subtraction before evaluating the original split. Avoid the
# signed overflow in commandTime + 1000 near the high end of the clock.
clock=part(outer,b'finalTime = pmove->cmd.serverTime;',b'pmove->ps->pmove_framecount =')
clock=clock.replace(b'finalTime > pmove->ps->commandTime + 1000',b'(int64_t)finalTime - pmove->ps->commandTime > 1000')
clock=clock.replace(b'return ( 0 ); // should not happen',b'return C1LC_OK;')
assert b'return C1LC_OK;' in clock and b'(int64_t)' in clock
emit('clock.inc',clock.strip()+b'\n')
split=part(outer,b'while ( pmove->ps->commandTime != finalTime )',b'//PM_CheckStuck')
assert split.count(b'PmoveSingle( pmove );')==1
emit('split.inc',split.replace(b'PmoveSingle( pmove );',b'''int result=PM_Cod1LinkSlice(pmove,profile,mode,&request);
        if(result!=C1LC_OK)return result;''').strip()+b'\n')
prev=(root/'iteration-0450/link.c').read_bytes().replace(b'\r\n',b'\n')
posture=(w.parent/'iteration-0449/bg_cod1_posture_state.h').read_bytes()
for sign,op in [(b'',b'+'),(b'-',b'-')]:
    expr=b'CP_Add(s->height,'+sign+b'CP_Mul(i->frametime,180))'
    assert posture.count(expr)==1
    posture=posture.replace(expr,b'wide?(float)((double)s->height'+op+b'(double)i->frametime*180.0):'+expr)
emit('posture.inc',posture)
include=b'../iteration-0449/bg_cod1_posture_state.h'
fixture=prev.split(b'static void linkedYaw(')[0]
assert fixture.count(include)==1
emit('fixture.inc',fixture.replace(include,b'posture.inc'))
lines=[]
for k,row in enumerate(json.loads((w/'original.json').read_bytes())):
    a=dict(mode=1,flags=0,buttons=0,span=50,fixed=0,timer=20,axes_in=[80,41,20])
    a.update(row['inputs'])
    lines.append('sample('+','.join(map(str,[k,*[a[key] for key in ('mode','flags','buttons','span','fixed','timer')],*a['axes_in'],a.get('eye',51)]))+');')
emit('cases.inc',('\n'.join(lines)+'\n').encode())
cg=(w.parent/'iteration-0449/candidate-src/src/cgame/cg_predict.c').read_bytes().replace(b'\r\n',b'\n')
emit('read.inc',part(cg,b'static qboolean CG_ReadPredictionCommands(',b'\n}')+b'\n}\n')
filtering=part(cg,b'qboolean havePrevious = CG_ReadPredictionCommands(',b'// check for a prediction error from last frame')
old=b'PM_UpdateViewAngles( cg_pmove.ps, &cg_pmove.cmd, CG_Trace );'
assert filtering.count(old)==1
assert filtering.count(b'cg.predictedPlayerState.commandTime')==1
filtering=filtering.replace(b'cg.predictedPlayerState.commandTime',b'cg_pmove.ps->commandTime')
emit('filter.inc',filtering.replace(old,b'''if(!PM_Cod1LinkPreAngles(&cg_pmove,&profile,priorMsec,priorSeconds))return 0;
            observedPre(&cg_pmove);''').strip()+b'\n')
emit('round.inc',part(cg,b'cg_pmove.cmd.serverTime = ( ( cg_pmove.cmd.serverTime',b'\n')+b'\n')
