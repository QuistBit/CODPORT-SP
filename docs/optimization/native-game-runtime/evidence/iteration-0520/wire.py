from pathlib import Path
import json,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0520')
s=w/'candidate-src/src'
def previous(n,f):
    p=ev/f'iteration-{n:04d}'/f
    t=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(t).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return t.decode()
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
q=previous(449,'extract.py')
exec(q.split("a=g.index(b'} ignoreField_t;')")[0].replace('iteration-0449','iteration-0520'))
p=previous(449,'wire.c').replace('extern int verify_record(const playerState_t *ps);','')
p=p.replace('static int transfers,records;','static int transfers;\nstatic playerState_t delivered;')
p=p.replace('records+=verify_record(&dest);','assert(dest.cod1ViewHands==ps->cod1ViewHands);delivered=dest;')
p=p[:p.index('void transfer(')]+'''void exchange(int wire,playerState_t *out){
    static playerState_t prior;
    playerState_t current={0};
    assert(sizeof(current)==1568 && PROTOCOL_VERSION==61 && COD1_STATE_ABI==85);
    current.cod1ViewHands=wire;
    current.cod1LinkMode=3;current.cod1LinkAngles[1]=-22.5f;
    current.cod1PronePitchValid=1;current.cod1PronePitchCentre=-11.125f;
    current.cod1ProneYaw=325.75f;current.cod1ProneBodyPitch=0.25f;
    check(NULL,&current);check(&prior,&current);check(&current,&current);
    prior=current;*out=delivered;
}
int exchanges(void){return transfers;}
'''
put('wire.c',p.encode())
cfg=body((s/'cgame/cg_main.c').read_bytes(),b'const char *CG_ConfigString( int index ) {')
nextsnap=body((s/'cgame/cg_snapshot.c').read_bytes(),b'static qboolean CG_SetNextSnap( snapshot_t *snap ) {')
assert b'CG_Cod1NextView( snap, previous )' in nextsnap
put('next.inc',cfg+b'\n'+nextsnap+b'\n')
a=previous(519,'observer.inc')
put('read.inc',a[a.index('static int readcount;'):a.index('static void start_player(')].encode())
vfs=previous(480,'vfs.py').replace("('plain','asan')","('wire-plain','wire-asan')").replace("'xanim/'","'weapons/sp/'")
vfs=vfs[:vfs.index('assert not chain')]+'''assert len(chain)==48 and not runs
data=json.loads(Path('DEFS.json').read_bytes())
assert [r[3] for r in chain]==[r[2] for r in data]
'''
put('receive.py',vfs.encode())
v=(s/'cgame/cg_cod1_viewmodel.h').read_bytes()
ads=(s/'cgame/cg_cod1_ads.h').read_bytes()
put('consumer.inc',b'\n'.join([piece(v,b'#include "../game/bg_cod1_viewprofile.h"',b'#include "../game/bg_cod1_reload.h"'),
    b'#include "../renderer/cod1_viewmodel14.h"',
    piece(ads,b'typedef struct {',b'static qboolean CG_Cod1SelectViewWeapon'),
    piece(v,b'static qhandle_t cg_cod1ViewModel;',b'static void CG_Cod1NativeReset(void);'),
    piece(v,b'typedef struct {qhandle_t model;int nativeAnimated,nativeKind;}',b'static qboolean CG_Cod1RegisterViewWeapon(')])+b'\n')
