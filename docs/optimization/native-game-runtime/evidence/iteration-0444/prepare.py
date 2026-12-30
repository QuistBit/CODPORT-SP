import json,hashlib
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0444')
s=w.parent/'iteration-0443/candidate-src'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
files={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
tree=pin(json.dumps(files,sort_keys=True,separators=(',',':')).encode())
assert len(files)==1912 and tree['sha256']=='354de97ba087c10c261e06a4d4f7cfe95f7a2a60d8ed977d6801ed42546687d8'
code=(s/'src/game/g_cod1_player_lifetime.inc').read_bytes()
(w/'mode.inc').write_bytes(code[code.index(b'enum { C1LINK_FREE'):code.index(b'static int Cod1LinkTailMode')])
tests=json.loads((w/'original.json').read_bytes())['matrix']
lines=['one('+','.join(map(str,[j]+row[:5]))+');' for j,row in enumerate(tests)]
(w/'bg_cod1_link_cmd.h').write_bytes(Path('docs/optimization/native-game-runtime/evidence/iteration-0442/bg_cod1_link_cmd.h').read_bytes())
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
held=json.loads((w/'held.json').read_bytes())
(w/'held.inc').write_bytes(('\n'.join('moving('+','.join(map(str,[j]+row[:4]))+');' for j,row in enumerate(held))+'\n').encode())
# Reuse the same eye state machine. Existing unbound callers keep their
# original rounding until the runtime precision is verified independently.
path='src/game/bg_cod1_posture_state.h'
original=(s/path).read_bytes()
old=b'static int COD1_PostureTick(cod1PostureState_t*s,const cod1PostureInput_t*i){'
new=b'''/* The x87 reversal path multiplies by a binary32 .01 before truncation.
 * Pass the precision explicitly, without changing the thread control word. */
static int CP_ReversalElapsed(int duration,int percent,int wide) {
 if(wide)return (int)((double)duration*(double)percent*(double).01f);
 return (int)CP_Mul(CP_Mul((float)duration,(float)percent),.01f);
}
static int COD1_PostureTickPrecision(cod1PostureState_t*s,const cod1PostureInput_t*i,int wide){'''
def change(data,a,b):
    assert data.count(a)==1
    return data.replace(a,b)
proposal=change(original,old,new)
proposal=change(proposal,b'(int)CP_Mul(CP_Mul((float)CP_Duration(s,i),(float)p),.01f)',b'CP_ReversalElapsed(CP_Duration(s,i),p,wide)')
proposal=change(proposal,b'#undef CURVE',old+b'\n return COD1_PostureTickPrecision(s,i,0);\n}\n#undef CURVE')
(w/'bg_cod1_posture_state.h').write_bytes(proposal)
import difflib
diff=difflib.unified_diff(original.decode().splitlines(True),proposal.decode().splitlines(True),fromfile='a/'+path,tofile='b/'+path)
patch=''.join(diff).replace('\r\n','\n').replace('\n \n','\n-\n+\n')
(w/'posture.patch').write_bytes(patch.encode())
