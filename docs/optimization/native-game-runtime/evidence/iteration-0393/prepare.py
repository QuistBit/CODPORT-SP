"""Prepare the E0395 typed Actor prediction pair over the exact E0394 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0393')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0392/candidate-src'
stage=w/'candidate-src'
game=Path('src/game')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
if __name__=='__main__':
    source=index(base)
    assert aggregate(source)['sha256']=='8284da517af6c931685ef30f23128a8321ff2a2911259c56e07160fc82453772'
    if not stage.exists():shutil.copytree(base,stage)
    def host(name):
        return 'gsc_host/g_cod1_actor_'+name+'.inc'
    vm='cod1_gsc/'
    apply(vm+'gsc_fixture.h',[('GSC_ACTOR_TELEPORT };',
        'GSC_ACTOR_TELEPORT,\n       GSC_ACTOR_BEGIN_PREDICTION, GSC_ACTOR_END_PREDICTION };')])
    apply(vm+'gsc_fixture.c',[
        ('descriptor <= ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_TELEPORT ?',
         'descriptor <= ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_END_PREDICTION ?'),
        ('"throwgrenade", "teleport"};', '"throwgrenade", "teleport",\n                                 "beginprediction", "endprediction"};')])
    apply(vm+'gsc_vm_actor_methods.inc',[(f'Actor grenade {s}',f'Actor {s}') for s in
        ('receiver or capability unavailable','callback reentered','method refused: %s',
         'void method returned a value','task or allocation retired')])
    apply(vm+'gsc_session.h',[('int64_t gsc_session_actor_frame_origin(',
        'int gsc_session_actor_method_bound(const GscSession *,const GscActorMethodRequest *,int (*)(void *),const void *);\nint64_t gsc_session_actor_frame_origin(')])
    apply(vm+'gsc_session.c',[('    int actor_method_enabled;',
        '    int actor_method_enabled;\n    const void *actor_method_active;')])
    bound="""/* This pointer exists only while Session is forwarding the VM request.
 * Do not turn a copied packet or an unrelated current callback into a grant. */
int gsc_session_actor_method_bound(const GscSession *s,const GscActorMethodRequest *request,
                                    int (*current)(void *),const void *context) {
    const SessionActorMethodLease *l=s?s->actor_method_active:NULL;
    return l && context==l && current==session_actor_method_current &&
        request==&l->forwarded && !l->checking && session_actor_method_scope(l);
}
"""
    apply(vm+'gsc_session_actor_methods.inc',[
        ('/* No Session snapshot',bound+'\n/* No Session snapshot'),
        ('    if (!session_actor_method_current(&lease))\n        return 0;\n    ok = lease.host.invoke',
         '    if (s->actor_method_active || !session_actor_method_current(&lease))\n        return 0;\n    s->actor_method_active=&lease;\n    ok = lease.host.invoke'),
        ('    if (ok != 1 || !session_actor_method_current(&lease))',
         '    s->actor_method_active=NULL;\n    if (ok != 1 || !session_actor_method_current(&lease))')])
    apply('g_cod1_actor_read_phase.h',[('int G_Cod1ActorReserveSettled(void);',
        'int G_Cod1ActorReserveSettled(void);\nstruct GscActorMethodRequest;\n'
        'int G_Cod1GamePredictionCurrent(const struct GscActorMethodRequest *,uint64_t,void *);\n'
        'const char *G_Cod1ActorPredictionInvoke(const struct GscActorMethodRequest *,uint64_t,void *);')])
    game_scope="""static uint64_t GscActorMethodFrame(void);
static GscActorMethodGameCall *gscPredictionCall;

int G_Cod1GamePredictionCurrent(const GscActorMethodRequest *request,uint64_t generation,void *context) {
    GscActorMethodGameCall *c=gscPredictionCall;
    if(!c || c!=context || c->request!=request || !generation ||
       generation!=GscActorMethodFrame() || c->checked ||
       !gsc_session_actor_method_bound(c->session,request,c->current,c->context))return 0;
    c->checked=1;
    return GscActorMethodGameCurrent(c) && generation==GscActorMethodFrame() &&
        gsc_session_actor_method_bound(c->session,request,c->current,c->context);
}
"""
    branch="""    if (request->method == GSC_ACTOR_BEGIN_PREDICTION || request->method == GSC_ACTOR_END_PREDICTION) {
        uint64_t frame=GscActorMethodFrame();
        if(gscPredictionCall || !frame || request->initializing || request->invalid_operands ||
           !gsc_session_actor_method_bound(call.session,request,current,context))return 0;
        gscPredictionCall=&call;
        why=G_Cod1ActorPredictionInvoke(request,frame,&call);
        gscPredictionCall=NULL;
        reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;
    } else if (request->method == GSC_ACTOR_TELEPORT) {"""
    apply(host('methods_game'),[
        ('    int now, previous_time, frame;', '    int now, previous_time, frame, checked;'),
        ('static int GscActorMethodGameInvoke(',game_scope+'\nstatic int GscActorMethodGameInvoke('),
        ('    if (request->method == GSC_ACTOR_TELEPORT) {',branch)])
    apply('gsc_host/g_cod1_gsc_test.c',[
        ('#include "g_cod1_actor_methods_game.inc"', '#include "../g_cod1_actor_read_phase.h"\n#include "g_cod1_actor_methods_game.inc"'),
        ('} gscFrameCursor;', '} gscFrameCursor;\nstatic uint64_t GscActorMethodFrame(void){return gscFrameCursor.generation;}')])
    actor="""/* The receiver can be in a death script. Liveness here means the exact
 * allocation is still bound, not that the Actor has positive health. */
const char *G_Cod1ActorPredictionInvoke(const GscActorMethodRequest *q,uint64_t frame,void *context) {
    C1GARecord *r,before;
    C1ActorXAnim *o;
    cod1ActorReadPhase_t first,after;
    uint64_t topology,topologyAfter,serial,receipt,identity;
    unsigned slot,index;
    int begin;
    if(!q || !frame || !context || !cod1NativeAnimEnabled || cod1GenericOperation.busy ||
       (q->method!=GSC_ACTOR_BEGIN_PREDICTION && q->method!=GSC_ACTOR_END_PREDICTION) ||
       q->now_ms!=level.time || !q->runtime_identity || q->entity.epoch!=cod1GenericEpoch ||
       (slot=q->entity.slot)>=MAX_GENTITIES || !(index=cod1ActorByEntity[slot]) ||
       index>COD1_ACTOR_CAPACITY)return "Actor prediction receiver unavailable";
    r=cod1GenericActors+(index-1);
    if(!r->used || !r->nodes || !r->names || !r->notify || !r->catalog || !r->revision ||
       r->runtime!=q->runtime_identity || r->lease.actorIndex!=index-1 ||
       !ActorRefEqual(&q->entity,&r->lease.entity) ||
       !ActorReservePhysical(r,frame,&first,&topology))return "Actor prediction owner unavailable";
    begin=q->method==GSC_ACTOR_BEGIN_PREDICTION;
    if(begin && !G_Cod1ActorReserveSettled())return "nested BeginPrediction";
    if(!begin && cod1ActorReserve.record!=r)return "EndPrediction without matching BeginPrediction";
    memcpy(&before,r,sizeof(before));
    receipt=cod1GenericReceipt;
    identity=r->notify->ownerIdentity;
    serial=r->notify->serial;
    /* Last external call before committing. Re-resolve the physical state
     * even if all VM task and Session checks were successful. */
    if(!receipt || !identity || !G_Cod1GamePredictionCurrent(q,frame,context) ||
       cod1GenericOperation.busy || receipt!=cod1GenericReceipt ||
       memcmp(r,&before,sizeof(before)) || r->notify->ownerIdentity!=identity ||
       r->notify->serial!=serial)return "Actor prediction owner changed";
    if(!begin) {
        /* End rechecks the physical owner against this saved phase. */
        if(cod1ActorReserve.topology!=topology ||
           memcmp(&cod1ActorReserve.phase,&first,sizeof(first)))return "EndPrediction phase changed";
        return ActorReserveEnd(r,frame)?NULL:"EndPrediction restore refused";
    }
    if(!G_Cod1ActorReserveSettled() || !ActorReservePhysical(r,frame,&after,&topologyAfter) ||
       topology!=topologyAfter || memcmp(&first,&after,sizeof(first)) ||
       !(o=ActorXAnimAcquire(r)) || !ActorReserveBegin(r,o,&after,topologyAfter))return "BeginPrediction snapshot refused";
    return NULL;
}"""
    apply(host('reserve'),[
        ('static int ActorReserveBegin(C1GARecord *r,C1ActorXAnim *o,uint64_t frame) {',
         'static int ActorReserveBegin(C1GARecord *r,C1ActorXAnim *o,const cod1ActorReadPhase_t *phase,uint64_t topology) {'),
        ('!G_Cod1ActorReserveSettled() || !frame || !ActorReserveReady(r,o) ||\n       !ActorReservePhysical(r,frame,&s->phase,&s->topology) ||',
         '!G_Cod1ActorReserveSettled() || !phase->generation || !ActorReserveReady(r,o) ||\n      '),
        ('    s->frame=frame;', '    s->phase=*phase;\n    s->topology=topology;\n    s->frame=phase->generation;'),
        ('static void ActorReserveRetire(unsigned index) {',
        actor+'\n\nstatic void ActorReserveRetire(unsigned index) {')])
    for name in ['frame_probe.c','session_probe.c','build_frame.cmd','extract.py','build_game.cmd']:
        path=e/name
        if path.exists() and path.resolve()!=(w/name).resolve():
            # PowerShell terminated the compiler fixtures with one CRLF.
            data=path.read_text().rstrip('\n').encode()+b'\r\n'
            dest=w/name
            if dest.exists():
                if dest.read_bytes()!=data:
                    raise RuntimeError(f'Preserving different local file {dest}')
            else:
                dest.write_bytes(data)
    candidate=index(stage)
    manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
              'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
    (w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
    print(len(manifest['changed']),manifest['source_hash_set'])
