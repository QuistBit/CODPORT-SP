import json,hashlib
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0448')
s=w.parent/'iteration-0447/candidate-src'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
files={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
tree=pin(json.dumps(files,sort_keys=True,separators=(',',':')).encode())
assert len(files)==1912 and tree['sha256']=='f927c56cef8583659a79f6912c889ff37794e2bebd8e9c599d0dafad920e7e77'
code=(s/'src/game/g_cod1_player_lifetime.inc').read_bytes()
mode=code[code.index(b'enum { C1LINK_FREE'):code.index(b'static int Cod1LinkTailMode')]
print(tree)
def emit(name,data):
    if __name__=='verify':assert data==(w/name).read_bytes()
    else:(w/name).write_bytes(data)
emit('mode.inc',mode)
for name in ('bg_cod1_link_cmd.h','bg_cod1_posture_state.h'):
    data=(w.parent/'iteration-0444'/name).read_bytes()
    ref=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0444/BUILD_INPUTS.json').read_bytes())['exact_inputs']
    assert pin(data)==ref[name]
    emit(name,data)
data=(w.parent/'iteration-0446/linked.inc').read_bytes()
src=(w.parent/'iteration-0444/bg_cod1_link_stance.h').read_bytes()
a=src.index(b'        m->cmd.wbuttons&=')
b=src.index(b'\n    }',a)
assert pin(src)==ref['bg_cod1_link_stance.h']
assert data==src[:a]+b'        BG_Cod1StanceCorrection(m,next);'+src[b:]+b'\n'
a=data.index(b'/* The collision top')
b=data.index(b'/* Requires original')
data=(data[:a]+data[b:]).replace(b'BG_Cod1LinkProneTop(&eye,&in)',b'BG_Cod1ProneTop(ps,m->cmd.serverTime)')
emit('linked.inc',data)
lines=[]
for j,(case,row) in enumerate(json.loads((w/'original.json').read_bytes())):
    inputs=dict(yaw=0,moving=1,first=.5,second=.5,solid=0,held=0,mode=1,fixed=0,span=50,body=0,auto=0,ground=8,limit=45)
    inputs.update(case)
    lines.append('one('+','.join(map(str,[j,*inputs.values(),-1]))+');')
for j,row in enumerate(json.loads((w/'coupled.json').read_bytes())['rows']):
    args=[100+j,49152,1,1,1,0,0,1,8 if row['fixed'] else 0,24 if row['fixed'] else 20,row['body'],0,8,45,row['prior']]
    lines.append('one('+','.join(map(str,args))+');')
emit('cases.inc',('\n'.join(lines)+'\n').encode())
move=(s/'src/game/bg_pmove.c').read_bytes()
math=(s/'src/game/q_math.c').read_bytes()
def body(b,signature):
    a=b.index(signature)
    return b[a:b.index(b'\n}',a)+2]
block=move[move.index(b'static void PM_DropTimers( void ) {'):move.index(b'void PM_UpdateViewAngles(')]
assert block.count(b'void PM_UpdateLean(')==1
emit('movement.inc',b'\n'.join([body(math,b'vec_t VectorNormalize( vec3_t v ) {'),
    body(math,b'void AngleVectors( const vec3_t angles,'),block,body(move,b'void PM_UpdateViewAngles(')])+b'\n')
emit('add.inc',body((s/'src/game/bg_misc.c').read_bytes(),b'void BG_AddPredictableEventToPlayerstate( int newEvent,')+b'\n')
