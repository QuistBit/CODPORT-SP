from pathlib import Path
w=Path('build/native-game-runtime/iteration-0455')
d=Path('docs/optimization/native-game-runtime/evidence')
s=w.parent/'iteration-0454/candidate-src/src'
base=d/'iteration-0443'
src=(base/'extract.py').read_text(encoding="utf-8-sig")
exec(src[src.index("m=(s/"):src.index("a=g.index")])
wire=(base/'wire.c').read_bytes()
emit('wire.inc',[wire.split(b'extern int verify_record')[0]])
c=(s/'client/cl_input.c').read_bytes()
emit('input.inc',[body(c,b'void CL_FinishMove( usercmd_t *cmd ) {')])
c=(s/'client/cl_cgame.c').read_bytes()
emit('ring.inc',[body(c,b'qboolean CL_GetUserCmd('),body(c,b'int CL_GetCurrentCmdNumber(')])
p=(s/'cgame/cg_predict.c').read_bytes()
p=p[p.index(b'void CG_PredictPlayerState( void ) {'):]
sel=piece(p,b'oldPlayerState = cg.predictedPlayerState;',b'if ( pmove_msec.integer < 8 )')
hook=b'cg.physicsTime = cg.nextSnap->serverTime;'
assert sel.count(hook)==1
emit('predict.inc',[piece(p,b'if ( !cg.validPPS ) {',b'// demo playback'),
    sel.replace(hook,hook+b'\n\t\t'+b'consume455();')])
v=(s/'cgame/cg_view.c').read_bytes()
v=v[v.index(b'cg.xyspeed = CG_Cod1BobSpeed( ps, cg.time );'):]
emit('render.inc',[piece(v,b'VectorCopy( ps->origin, cg.refdef.vieworg );',b'// add error decay')])
pred=(s/'cgame/cg_predict.c').read_bytes()
emit('read.inc',[body(pred,b'static qboolean CG_ReadPredictionCommands(')])
loop=piece(p,b'for ( cmdNum = current - CMD_BACKUP + 1 ;',b'// check for a prediction error from last frame')
fixed=piece(loop,b'if ( cg_pmove.pmove_fixed )',b"// don't do anything if the time")
assert b'PM_UpdateViewAngles' in fixed and b'!havePrevious' in loop
emit('loop.inc',[loop.replace(fixed,b'assert(!cg_pmove.pmove_fixed);\n')+b'        boundary455();\n\t}'])
