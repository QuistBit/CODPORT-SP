"""Prepare the E0398 animMode over the exact E0397 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0396')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0395/candidate-src'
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
    assert aggregate(source)['sha256']=='e85db1752ff96765c33e41dd94738f4b6068f3366d4bae093e1f6029f23d5a4a'
    if not stage.exists():shutil.copytree(base,stage)
    def host(name):
        return 'gsc_host/g_cod1_actor_'+name+'.inc'
    vm='cod1_gsc/'
    vm_mode="""/* Only the actual synchronous map invocation may lend this frame.
 * Entity validation and source AnimationStep are separate scopes. */
static const R232ActorAnimationLease *mapModeLease;
static const GscActorAnimationRequest *mapModeInput,*mapModeExpected;
uint64_t R232MapModeFrame(const GscRuntime *r,const GscActorAnimationRequest *q,
                           int (*current)(void *),void *ctx) {
    const R232ActorAnimationLease *l=mapModeLease;
    if(!l || l!=ctx || l->checking || current!=actor_animation_current ||
       !r || r!=l->runtime || !r->map_actor_animations_enabled || r->r243_source_step_active ||
       !q || q!=mapModeInput || q->method!=GSC_ACTOR_ANIMATION_ANIM_MODE ||
       memcmp(q,mapModeExpected,sizeof(*q)) || !actor_animation_scope(l) ||
       !r->r237_frame_open)return 0;
    return r->r237_frame_generation;
}

"""
    invoke='    error[0]=0;ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);error[sizeof(error)-1]=0;'
    apply(vm+'gsc_vm_r232_actor_animations.inc',[
        ('/* Method12 owns an independent sealed call.',vm_mode+'/* Method12 owns an independent sealed call.'),
        (invoke,'''    if(kind==GSC_ACTOR_ANIMATION_ANIM_MODE && r->map_actor_animations_enabled && !source) {
        if(mapModeLease)goto retired;
        mapModeLease=&l;mapModeInput=&q;mapModeExpected=&original;
        error[0]=0;
        ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);
        mapModeLease=NULL;mapModeInput=mapModeExpected=NULL;
        error[sizeof(error)-1]=0;
    } else {
    '''+invoke+'''
    }''')])
    mode_session="""extern uint64_t R232MapModeFrame(const GscRuntime *,const GscActorAnimationRequest *,int (*)(void *),void *);
static SessionMapActorAnimationLease *sessionMapModeActive;
/* A failed take in a map call must not fall through to a different owner. */
int MapModeSessionTake(const GscActorAnimationRequest *q,int (*current)(void *),void *ctx,
                       const void **session,uint64_t *frame) {
    SessionMapActorAnimationLease *l=sessionMapModeActive;
    if(!l)return current==session_map_actor_animation_current?-1:0;
    if(!q || q!=&l->q || ctx!=l || l->taken || l->checking ||
       current!=session_map_actor_animation_current || !session_map_actor_animation_scope(l) ||
       !(*frame=R232MapModeFrame(l->r,l->borrowed,l->current,l->context)))return -1;
    *session=l->s;
    l->taken=1;
    return 1;
}
"""
    line=' ok=fence(fenceContext)&&l.host.invoke(l.host.user,&l.q,error,cap,fence,fenceContext)==1&&fence(fenceContext)&&(!command||l.taken);'
    apply(vm+'gsc_session_map_actor_animations.inc',[
        ('static int session_map_actor_animation_invoke(',mode_session+'static int session_map_actor_animation_invoke('),
        (line,''' if(l.q.method==GSC_ACTOR_ANIMATION_ANIM_MODE){
  if(sessionMapModeActive||!R232MapModeFrame(l.r,input,current,ctx)||!fence(fenceContext))return 0;
  sessionMapModeActive=&l;
  ok=l.host.invoke(l.host.user,&l.q,error,cap,fence,fenceContext)==1&&l.taken;
  sessionMapModeActive=NULL;
  ok=ok&&fence(fenceContext);
 }else '''+line.lstrip())])
    writer="""/* GAME 68C60. EndPrediction restores the Actor override but the
 * Entity bit is external to the transferred spans. No clock is advanced. */
static int ActorModeNumber(const char *name) {
    if(!strcmp(name,"nophysics"))return 8;
    if(!strcmp(name,"gravity"))return 4;
    if(!strcmp(name,"nogravity"))return 6;
    if(!strcmp(name,"angle deltas"))return 3;
    if(!strcmp(name,"none"))return 0;
    return -1;
}
static int ActorModeStore(cod1ActorRecord_t *a,int mode) {
    if(mode==8) {
        a->nativeMode264=8;
        a->nativeData.entity.nativeEntityFlags|=UINT32_C(0x10000);
    } else {
        a->nativeData.entity.nativeEntityFlags&=~UINT32_C(0x10000);
        if(mode<0)return 0;
        a->nativeMode264=(uint32_t)mode;
    }
    return 1;
}

extern int MapModeSessionTake(const GscActorAnimationRequest *,int (*)(void *),void *,const void **,uint64_t *);
static int ActorMapMode(const GscActorAnimationRequest *q,int (*current)(void *),void *ctx,
                        const void *session,uint64_t frame,int mode) {
    C1GARecord *r,before;
    cod1ActorRecord_t *a;
    cod1ActorReadPhase_t first,after;
    unsigned slot=q->entity.slot,index;
    uint64_t topology,model,receipt=cod1GenericReceipt,identity,serial;
    uint32_t previous,flags;
    int settled=G_Cod1ActorReserveSettled();
    if(!current || !session || !frame || !receipt || !cod1NativeAnimEnabled ||
       q->now_ms!=level.time || !q->runtime_identity || !q->catalog_identity ||
       q->entity.epoch!=cod1GenericEpoch || slot>=MAX_GENTITIES ||
       !(index=cod1ActorByEntity[slot]) || index>COD1_ACTOR_CAPACITY ||
       cod1GenericOperation.busy || cod1ActorAnimationMotionOperation.busy ||
       cod1ActorImmediateOperation.busy || cod1ActorAnimationMotions[index-1].used)return 0;
    r=cod1GenericActors+(index-1);
    if(!r->used || !r->revision || !r->notify || !r->nodes || !r->names ||
       r->runtime!=q->runtime_identity || r->catalog!=q->catalog_identity ||
       r->lease.actorIndex!=index-1 || !ActorRefEqual(&q->entity,&r->lease.entity) ||
       !ActorReservePhysical(r,frame,&first,&topology) || first.instance!=session ||
       (!settled && !ActorReserveMatches(r,frame,&first,topology)))return 0;
    a=cod1Actors+(index-1);
    previous=a->nativeMode264;
    flags=a->nativeData.entity.nativeEntityFlags;
    identity=r->notify->ownerIdentity;
    serial=r->notify->serial;
    memcpy(&before,r,sizeof(before));
    if(!identity || current(ctx)!=1 || !ActorControllerForeignMutationAllowed() ||
       !cod1NativeAnimEnabled || cod1GenericOperation.busy || cod1ActorAnimationMotionOperation.busy ||
       cod1ActorImmediateOperation.busy || cod1ActorAnimationMotions[index-1].used ||
       receipt!=cod1GenericReceipt || memcmp(&before,r,sizeof(before)) ||
       identity!=r->notify->ownerIdentity || serial!=r->notify->serial ||
       !ActorReservePhysical(r,frame,&after,&model) || model!=topology || memcmp(&first,&after,sizeof(first)) ||
       settled!=G_Cod1ActorReserveSettled() || (!settled && !ActorReserveMatches(r,frame,&after,model)) ||
       previous!=a->nativeMode264 || flags!=a->nativeData.entity.nativeEntityFlags)return 0;
    return ActorModeStore(a,mode);
}
static int ActorModeDispatch(const GscActorAnimationRequest *input,char *error,size_t cap,
                             int (*current)(void *),void *ctx,int *legacyMode) {
    const void *session=NULL;
    uint64_t frame=0;
    int mode,bound;
    if(!ActorControllerForeignMutationAllowed() || input->method!=GSC_ACTOR_ANIMATION_ANIM_MODE ||
       input->precision_bits!=53 || input->rounding || !input->runtime_identity || !input->catalog_identity ||
       !memchr(input->notify,0,sizeof(input->notify)))return 0;
    mode=ActorModeNumber(input->notify);
    bound=MapModeSessionTake(input,current,ctx,&session,&frame);
    if(bound<0)return 0;
    if(bound) {
        int ok=ActorMapMode(input,current,ctx,session,frame,mode);
        if(!ok && mode<0 && cap)snprintf(error,cap,"invalid animMode");
        return ok;
    }
    if(mode!=4 && mode!=6)return 0;
    *legacyMode=mode;
    return -1;
}

"""
    apply(host('animation_motion'),[
        ('static int ActorAnimationMotionInvoke(',writer+'static int ActorAnimationMotionInvoke('),
        (''' if(!ActorControllerForeignMutationAllowed())return 0;
 q=*input;if(q.method!=GSC_ACTOR_ANIMATION_ANIM_MODE||q.precision_bits!=53||q.rounding||!q.runtime_identity||!q.catalog_identity||!memchr(q.notify,0,sizeof(q.notify)))return 0;
 mode=!strcmp(q.notify,"gravity")?4:!strcmp(q.notify,"nogravity")?6:0;if(!mode)return 0;ref=q.entity;''',''' ok=ActorModeDispatch(input,error,cap,current,ctx,&mode);
 if(ok>=0)return ok;
 ok=0;q=*input;ref=q.entity;'''),
        ('cod1ActorAnimationMotions[c->lease.actorIndex]=next;cod1Actors[c->lease.actorIndex].nativeMode264=(uint32_t)mode;cod1Actors[c->lease.actorIndex].nativeData.entity.nativeEntityFlags&=~UINT32_C(0x10000);ok=1;',
         'cod1ActorAnimationMotions[c->lease.actorIndex]=next;ok=ActorModeStore(cod1Actors+c->lease.actorIndex,mode);')])
    # Mode had exactly one route through Core. Keep the public buffer checks
    # and dispatch before either local request snapshot is constructed.
    immediate=""" GscActorAnimationRequest q;int owned,ok,kind=4;
 if(!input||!current||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||ActorImmediatePrivate(input,sizeof(*input))||ActorImmediatePrivate(error,cap))return 0;
"""
    apply(host('immediate_host'),[
        (' if(q.method==GSC_ACTOR_ANIMATION_ANIM_MODE)return ActorAnimationMotionInvoke(input,error,cap,current,ctx);\n',''),
        (immediate,immediate+' if(input->method==GSC_ACTOR_ANIMATION_ANIM_MODE)return ActorAnimationMotionInvoke(input,error,cap,current,ctx);\n')])
    for name in ['frame_probe.c','session_probe.c','build_frame.cmd','extract.py','build_game.cmd','vm_probe.c']:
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
