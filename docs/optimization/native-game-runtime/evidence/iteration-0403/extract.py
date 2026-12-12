from pathlib import Path
w=Path('build/native-game-runtime/iteration-0403')
for name in ['baseline','plain','asan']:
    out=w/name
    out.mkdir(exist_ok=True)
    src=(w.parent/'iteration-0402/candidate-src' if name=='baseline' else w/'game-final/obj/inputs')/'src/game/gsc_host'
    def read(file):return (src/file).read_bytes()
    def piece(data,a,b):
        i=data.index(a)
        return data[i:data.index(b,i)]
    t=read('g_cod1_turret_animation_host.inc')
    r=read('g_cod1_turret_host.inc')
    (out/'records.inc').write_bytes(piece(r,b'#define C1T_CAPACITY',b'static int TurretAnimationGunSamples')+
         piece(t,b'typedef struct {',b'static int ActorGenericTurretCommit'))
    (out/'production.inc').write_bytes(piece(t,b'static int TurretAnimationEnter(',b'#include "../../qcommon/cod1_actor_scripted_record14.h"')+
         piece(t,b'static int TrainingRigAssociate(',b'static int TurretAnimationBuffers(')+
         piece(t,b'static int TurretAnimationInvoke(',b'const GscTurretAnimationHost *G_Cod1TurretAnimationHost('))
