"""Prepare the E0397 LerpPosition step over the exact E0396 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0395')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0394/candidate-src'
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
    assert aggregate(source)['sha256']=='cd0c6f86c1eaac87146bef3c2fb031aeec38fc8cd1f3f0a2421028d806d250b5'
    if not stage.exists():shutil.copytree(base,stage)
    def host(name):
        return 'gsc_host/g_cod1_actor_'+name+'.inc'
    vm='cod1_gsc/'
    apply(vm+'gsc_fixture.h',[
        ('GSC_ACTOR_PREDICT_ANIM };','GSC_ACTOR_PREDICT_ANIM, GSC_ACTOR_LERP_POSITION };'),
        ('        int notify;\n    } operand;', '        struct { float origin[3], angles[3]; } lerp;\n        int notify;\n    } operand;')])
    apply(vm+'gsc_fixture.c',[
        ('ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_PREDICT_ANIM ?', 'ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_LERP_POSITION ?'),
        ('"endprediction", "predictanim"};', '"endprediction", "predictanim", "lerpposition"};')])
    apply(vm+'gsc_vm_actor_methods.inc',[
        ('    if (request.method == GSC_ACTOR_PREDICT_ANIM) {','''    if (request.method == GSC_ACTOR_LERP_POSITION) {
        request.invalid_operands = argc < 2 || !args ||
            args[0].kind != V_VECTOR || args[1].kind != V_VECTOR;
        if (!request.invalid_operands) {
            memcpy(request.operand.lerp.origin,args[0].vector,sizeof(request.operand.lerp.origin));
            memcpy(request.operand.lerp.angles,args[1].vector,sizeof(request.operand.lerp.angles));
        }
    } else if (request.method == GSC_ACTOR_PREDICT_ANIM) {''')])
    apply(host('methods_game'),[
        ('request->method == GSC_ACTOR_PREDICT_ANIM) {',
         'request->method == GSC_ACTOR_PREDICT_ANIM || request->method == GSC_ACTOR_LERP_POSITION) {')])
    lerp="""/* LerpPosition owns the real entity transform, not the physics origin.
 * Pin just the affected fields across the VM callback. Rollback uses
 * the same physical spans as Begin/End, including both port mirrors. */
typedef struct {
    vec3_t origin,angles,mirrorOrigin,mirrorAngles;
    float pitch,yaw,yawCopy;
    uint32_t velocity[3],ground,delta[3];
} C1ActorLerpFields;

static void ActorLerpRead(const cod1ActorRecord_t *a,const gentity_t *ent,C1ActorLerpFields *f) {
    memcpy(f->origin,ent->r.currentOrigin,12);
    memcpy(f->angles,ent->r.currentAngles,12);
    memcpy(f->mirrorOrigin,a->nativeData.entity.origin,12);
    memcpy(f->mirrorAngles,a->nativeData.entity.angles,12);
    f->pitch=a->nativeData.orientation.pitch;
    f->yaw=a->nativeData.orientation.yaw;
    f->yawCopy=a->nativeData.orientation.yawCopy;
    memcpy(f->velocity,a->defaults.lifeWords+3,12);
    f->ground=a->defaults.lifeWords[6];
    memcpy(f->delta,a->defaults.lifeWords+11,12);
}

static const char *ActorLerpPosition(C1GARecord *r,const GscActorMethodRequest *q,
                                     uint64_t frame,void *context,
                                     const cod1ActorReadPhase_t *phase,uint64_t topology) {
    C1GARecord before;
    C1ActorLerpFields old={0},check={0};
    cod1ActorReadPhase_t now;
    cod1ActorRecord_t *a=cod1Actors+r->lease.actorIndex;
    gentity_t *ent=g_entities+r->lease.entity.slot;
    const float *origin=q->operand.lerp.origin,*angles=q->operand.lerp.angles;
    uint64_t receipt=cod1GenericReceipt,identity=r->notify->ownerIdentity,serial=r->notify->serial,model;
    int i,settled=G_Cod1ActorReserveSettled();
    float velocity[3],pitch,yaw;
    if(a->nativeMode264!=8)return "LerpPosition requires nophysics";
    if(!settled && !ActorReserveMatches(r,frame,phase,topology))return "LerpPosition foreign reserve";
    if(q->invalid_operands || !ActorQuantizeAngle(angles[0],&pitch) ||
       !ActorQuantizeAngle(angles[1],&yaw) || !isfinite(angles[2]))return "LerpPosition angles unavailable";
    ActorLerpRead(a,ent,&old);
    for(i=0;i<3;i++) {
        volatile float delta=origin[i]-old.origin[i];
        velocity[i]=delta*20.0f;
        if(!isfinite(velocity[i]))return "LerpPosition invalid displacement";
    }
    memcpy(&before,r,sizeof(before));
    if(!receipt || !identity || !G_Cod1GamePredictionCurrent(q,frame,context) ||
       cod1GenericOperation.busy || receipt!=cod1GenericReceipt || memcmp(r,&before,sizeof(before)) ||
       r->notify->ownerIdentity!=identity || r->notify->serial!=serial ||
       !ActorReservePhysical(r,frame,&now,&model) || model!=topology || memcmp(&now,phase,sizeof(now)) ||
       a->nativeMode264!=8 || settled!=G_Cod1ActorReserveSettled() ||
       (!settled && !ActorReserveMatches(r,frame,&now,model)))return "LerpPosition owner changed";
    ActorLerpRead(a,ent,&check);
    if(memcmp(&old,&check,sizeof(old)))return "LerpPosition state changed";
    memcpy(ent->r.currentAngles,angles,12);
    memcpy(a->nativeData.entity.angles,angles,12);
    a->nativeData.orientation.pitch=pitch;
    a->nativeData.orientation.yaw=a->nativeData.orientation.yawCopy=yaw;
    memcpy(a->defaults.lifeWords+3,velocity,12);
    memset(a->defaults.lifeWords+11,0,12);
    memcpy(ent->r.currentOrigin,origin,12);
    memcpy(a->nativeData.entity.origin,origin,12);
    a->defaults.lifeWords[6]=(old.ground&UINT32_C(0xffff0000))|2047u;
    return NULL;
}

"""
    apply(host('reserve'),[
        ('''static int ActorReserveCurrent(const C1GARecord *r,uint64_t frame) {
    const C1ActorReserve *s=&cod1ActorReserve;
    cod1ActorReadPhase_t phase;
    uint64_t topology;''','''static int ActorReserveOwnerCurrent(const C1GARecord *r,uint64_t frame) {
    const C1ActorReserve *s=&cod1ActorReserve;'''),
        ('''        s->treeRevision==s->owner->tree.revision &&
        ActorReservePhysical(r,frame,&phase,&topology) && topology==s->topology &&
        (!s->fields.present || cod1ActorImmediate[r->lease.actorIndex].runtime) &&
        !memcmp(&phase,&s->phase,sizeof(phase));''','''        s->treeRevision==s->owner->tree.revision;
}

static int ActorReservePhaseMatches(const C1GARecord *r,const cod1ActorReadPhase_t *phase,uint64_t topology) {
    const C1ActorReserve *s=&cod1ActorReserve;
    return topology==s->topology &&
        (!s->fields.present || cod1ActorImmediate[r->lease.actorIndex].runtime) &&
        !memcmp(phase,&s->phase,sizeof(*phase));
}

/* Reuse only a physical read made on this side of the callback. */
static int ActorReserveMatches(const C1GARecord *r,uint64_t frame,const cod1ActorReadPhase_t *phase,uint64_t topology) {
    return ActorReserveOwnerCurrent(r,frame) && ActorReservePhaseMatches(r,phase,topology);
}

static int ActorReserveCurrent(const C1GARecord *r,uint64_t frame) {
    cod1ActorReadPhase_t phase;
    uint64_t topology;
    return ActorReserveOwnerCurrent(r,frame) && ActorReservePhysical(r,frame,&phase,&topology) &&
        ActorReservePhaseMatches(r,&phase,topology);'''),
        ('static uint64_t ActorPredictionResources(void);',lerp+'static uint64_t ActorPredictionResources(void);'),
        ('q->method!=GSC_ACTOR_PREDICT_ANIM) ||','q->method!=GSC_ACTOR_PREDICT_ANIM &&\n        q->method!=GSC_ACTOR_LERP_POSITION) ||'),
        ('    begin=q->method==GSC_ACTOR_BEGIN_PREDICTION;',
         '    if(q->method==GSC_ACTOR_LERP_POSITION)return ActorLerpPosition(r,q,frame,context,&first,topology);\n    begin=q->method==GSC_ACTOR_BEGIN_PREDICTION;')])
    for name in ['frame_probe.c','session_probe.c','build_frame.cmd','extract.py','build_game.cmd','regression.cmd','physics.c','build_physics.cmd']:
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
