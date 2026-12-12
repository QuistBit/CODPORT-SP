from pathlib import Path
import hashlib,sys,zipfile
w=Path('build/native-game-runtime/iteration-0419')
s=w/'candidate-src/src/game/gsc_host'
base=w.parent/'iteration-0418/candidate-src/src/game/gsc_host'
def seg(name,start,end='',old=False):
    a=((base if old else s)/('g_cod1_actor_'+name+'.inc')).read_text(encoding="utf-8")
    n=a.index(start)
    return a[n:a.index(end,n) if end else a.index('\n}',n)+2].rstrip()
def common(name,start,end=''):
    z=seg(name,start,end)
    assert z==seg(name,start,end,True)
    return z
def emit(name,pieces):
    p=w/name
    raw=('\n'.join(pieces)+'\n').encode()
    if __name__=='verify':assert p.read_bytes()==raw
    else:p.write_bytes(raw)
emit('types.inc',[
 common('registry','#include "../g_cod1_actor.h"','} cod1ActorRecord_t;')+'\n} cod1ActorRecord_t;',
 common('generic_host','#define C1GA_COUNT','#include "g_cod1_actor_pose_read.h"'),
 common('current_root','typedef struct {','typedef struct {\n    GscEntityRef owner'),
 common('face_frame','typedef struct {','} C1FaceFrame;')+'\n} C1FaceFrame;',
 common('face_frame','typedef struct {\n GscEntityRef owner;cod1ActorLease_t lease;C1GARecord saved,stage;','} C1FaceFrameCall;')+'\n} C1FaceFrameCall;',
 common('scripted_record','typedef struct {','static C1NormalOperation cod1NormalOperation;')])
emit('common.inc',[
 common('generic_host','static int ActorGenericBuild(void) {'),
 common('generic_host','static int ActorGenericBinding(const GscAnimationLengthRequest *a,uint64_t runtime) {'),
 common('current_root','static const c1ago14Prepared_t *ActorCurrentRootPrepared(void) {','/* Only the mounted'),
 common('notify_names','static const char actorGenericEmptyName','static int ActorGenericNamesEqual'),
 common('scripted_resources','static int ActorScriptedIndex(unsigned ordinal){','static int ActorScriptedSamplerBank('),
 common('scripted_record','static int ActorNormalLeafSample('),
 common('scripted_record','static int ActorNormalLook104(')])
for old in (True,False):
    pieces=[seg('named_notify','static void ActorGenericNamedCancel'+('Subtree' if old else 'Cell'),'static int ActorGenericNamedLeafStage(',old),
            seg('scripted_frame','static int ActorScriptedMutate','static int ActorScriptedInvoke(',old),
            seg('scripted_record','static int ActorNormalNativeOrdinal(','static int ActorNormalBinding(',old),
            seg('scripted_record','static int ActorNormalConstruct(' if old else 'static int ActorNormalClearInner(','static int ActorNormalStart(',old)]
    if old:
        keys=['ActorGenericNamedCancelSubtree','ActorScriptedMutate','ActorNormalNativeOrdinal','ActorNormalConstruct']
        pieces=['#define '+k+' Old'+k for k in keys]+pieces+['#undef '+k for k in keys]
    emit('baseline.inc' if old else 'candidate.inc',pieces)
if __name__!='verify':
    z=zipfile.ZipFile(Path(sys.argv[1])/'main/pak0.pk3')
    for n,name in [(899,'moody_waving_Imuphere'),(900,'moody_dialogue_idle1'),(887,'foley_talking_loopA'),(888,'foley_talking_loopB'),(889,'foley_breathing_loop')]:
        data=z.read('xanim/training_'+name)
        p=w/(str(n)+'.bin')
        assert not p.exists() or p.read_bytes()==data
        p.write_bytes(data)
        print(n,len(data),hashlib.sha256(data).hexdigest())
