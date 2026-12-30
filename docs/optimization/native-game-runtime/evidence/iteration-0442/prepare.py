import json,hashlib
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0442')
s=w.parent/'iteration-0440/candidate-src'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
files={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
tree=pin(json.dumps(files,sort_keys=True,separators=(',',':')).encode())
assert len(files)==1912 and tree['sha256']=='73dbc9545ae7a6e6cd878efebef6f3e75ea3aa5c2673cab01f5b1abd5998c5a1'
code=(s/'src/game/g_cod1_player_lifetime.inc').read_bytes()
(w/'mode.inc').write_bytes(code[code.index(b'enum { C1LINK_FREE'):code.index(b'static int Cod1LinkTailMode')])
tests=json.loads((w/'original.json').read_bytes())['rows']
lines=[]
for j,row in enumerate(tests):
    mode,time,pitch,buttons,flags,fixed=row['input']
    args=[j,100 if mode<4 else 0,int(mode in (1,5)),time,pitch,buttons>>12,
        (flags>>20)&3|int(bool(flags&0x4000))*4,fixed,int(row['case']=='right_air')]
    lines.append('one('+','.join(map(str,args))+');')
(w/'cases.inc').write_bytes(('\n'.join(lines)+'\n').encode())
print(tree,len(tests))
move=(s/'src/game/bg_pmove.c').read_bytes()
math=(s/'src/game/q_math.c').read_bytes()
def body(b,signature):
    a=b.index(signature)
    return b[a:b.index(b'\n}',a)+2]
block=move[move.index(b'static void PM_DropTimers( void ) {'):move.index(b'void PM_UpdateViewAngles(')]
assert block.count(b'void PM_UpdateLean(')==1
(w/'movement.inc').write_bytes(b'\n'.join([body(math,b'vec_t VectorNormalize( vec3_t v ) {'),
    body(math,b'void AngleVectors( const vec3_t angles,'),block,body(move,b'void PM_UpdateViewAngles(')])+b'\n')
