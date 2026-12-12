"""Prepare the E0396 PredictAnim step over the exact E0395 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0394')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0393/candidate-src'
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
    assert aggregate(source)['sha256']=='53f22a26d202a86f625600d62070f6cebd00f925dd5878c56e11fbf7857a7149'
    if not stage.exists():shutil.copytree(base,stage)
    def host(name):
        return 'gsc_host/g_cod1_actor_'+name+'.inc'
    vm='cod1_gsc/'
    apply(vm+'gsc_fixture.h',[
        ('GSC_ACTOR_END_PREDICTION };','GSC_ACTOR_END_PREDICTION, GSC_ACTOR_PREDICT_ANIM };'),
        ('    } operand;\n} GscActorMethodRequest;', '        int notify;\n    } operand;\n} GscActorMethodRequest;'),
        ('int gsc_program_select_actor_method(', 'int gsc_runtime_actor_method_note(GscRuntime *,const GscActorMethodRequest *,int (*)(void *),void *,unsigned,const char *,const char *);\nint gsc_program_select_actor_method(')])
    apply(vm+'gsc_fixture.c',[
        ('GscActorMethodHost actor_method; int actor_method_enabled;', 'GscActorMethodHost actor_method; int actor_method_enabled; void *actor_method_active;'),
        ('ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_END_PREDICTION ?', 'ENTITY_METHOD_ACTOR_METHOD_BASE + GSC_ACTOR_PREDICT_ANIM ?'),
        ('"beginprediction", "endprediction"};', '"beginprediction", "endprediction", "predictanim"};'),
        ('actor_method_kind(descriptor)==GSC_ACTOR_TELEPORT;', 'actor_method_kind(descriptor)==GSC_ACTOR_TELEPORT ||\n            actor_method_kind(descriptor)==GSC_ACTOR_PREDICT_ANIM;')])
    note="""static int payload_deliver(GscRuntime *,const GscEntityRef *,const char *,const Value *,int,int);

/* Stage owned strings while GAME still has an unpublished transaction.
 * This path does not call any host, deliver an event or run a task. */
int gsc_runtime_actor_method_note(GscRuntime *r,const GscActorMethodRequest *request,
    int (*current)(void *),void *context,unsigned count,const char *event,const char *payload) {
    ActorMethodVmLease *l=r?r->actor_method_active:NULL;
    ActorMethodNote *note;
    const char *a,*b;
    if(!l || context!=l || l->request!=request || current!=actor_method_vm_current ||
       l->checking || !actor_method_vm_scope(l) || request->method!=GSC_ACTOR_PREDICT_ANIM ||
       !request->operand.notify || !r->event_payloads_enabled || !count || count>1024 ||
       !event || !payload || !(a=memchr(event,0,64)) || a==event ||
       !(b=memchr(payload,0,128)) || b==payload)return 0;
    if(!l->notes) {
        l->notes=malloc(count*sizeof(*note));
        if(!l->notes)return 0;
        l->capacity=count;
    }
    if(l->capacity!=count || l->count>=count)return 0;
    note=l->notes+l->count++;
    memcpy(note->event,event,(size_t)(a-event)+1);
    memcpy(note->payload,payload,(size_t)(b-payload)+1);
    return 1;
}

/* Commit the prepared notifications to the ordinary VM queue. Never call
 * the external scheduler recursively from an executing receiver. */
static int actor_method_deliver(ActorMethodVmLease *l,int line) {
    unsigned i;
    if(l->count!=l->capacity)return 0;
    for(i=0;i<l->count;i++) {
        const ActorMethodNote *note=l->notes+i;
        Value v={0};
        v.kind=V_STRING;
        memcpy(v.str,note->payload,strlen(note->payload)+1);
        if(payload_deliver(l->runtime,&l->snapshot.entity,note->event,&v,1,line)<0 ||
           !actor_method_vm_current(l))return 0;
    }
    return 1;
}"""
    apply(vm+'gsc_vm_actor_methods.inc',[
        ('typedef struct {\n    GscRuntime *runtime;', 'typedef struct {char event[64],payload[128];} ActorMethodNote;\ntypedef struct {\n    ActorMethodNote *notes;\n    unsigned count,capacity;\n    GscRuntime *runtime;'),
        ('static int actor_method_vm_invoke(',note+'\n\nstatic int actor_method_vm_invoke('),
        ('    if (request.method == GSC_ACTOR_GRENADE_CHECK) {',
         '''    if (request.method == GSC_ACTOR_PREDICT_ANIM) {
        int32_t n=0;
        request.invalid_operands=argc<1 || !args || !scalar_get_integer(runtime,args,line,&n);
        if(runtime->error[0])goto retired;
        request.operand.notify=n!=0;
    } else if (request.method == GSC_ACTOR_GRENADE_CHECK) {'''),
        ('    ok = lease.host.invoke(', '    runtime->actor_method_active=&lease;\n    ok = lease.host.invoke('),
        ('    error[sizeof(error)-1] = 0;', '    runtime->actor_method_active=NULL;\n    error[sizeof(error)-1] = 0;'),
        ('    runtime->entity_method_busy = 0;\n\n    if (ok != 1)',
         '''    if(request.method==GSC_ACTOR_PREDICT_ANIM && ok==1) {
        if(reply.kind!=GSC_ACTOR_METHOD_RESULT_INTEGER || (reply.integer!=0 && reply.integer!=1) ||
           !actor_method_deliver(&lease,line))goto retired;
        free(lease.notes);
        runtime->entity_method_busy=0;
        if(out)scalar_integer(out,reply.integer);
        return 1;
    }
    free(lease.notes);
    runtime->entity_method_busy = 0;

    if (ok != 1)'''),
        ('retired:\n    runtime->entity_method_busy', 'retired:\n    free(lease.notes);\n    runtime->entity_method_busy')])
    apply(vm+'gsc_session.h',[('int gsc_session_actor_method_bound(', 'int gsc_session_actor_method_note(GscSession *,const GscActorMethodRequest *,int (*)(void *),void *,unsigned,const char *,const char *);\nint gsc_session_actor_method_bound(')])
    stage_note="""int gsc_session_actor_method_note(GscSession *s,const GscActorMethodRequest *q,
    int (*current)(void *),void *context,unsigned count,const char *event,const char *payload) {
    const SessionActorMethodLease *l;
    if(!gsc_session_actor_method_bound(s,q,current,context))return 0;
    l=s->actor_method_active;
    return gsc_runtime_actor_method_note(s->runtime,l->input,l->vm_current,l->vm_context,count,event,payload);
}"""
    apply(vm+'gsc_session_actor_methods.inc',[('/* No Session snapshot',stage_note+'\n\n/* No Session snapshot')])
    apply('g_cod1_actor_read_phase.h',[
        ('const char *G_Cod1ActorPredictionInvoke(const struct GscActorMethodRequest *,uint64_t,void *);',
         'int G_Cod1GamePredictionNote(const struct GscActorMethodRequest *,uint64_t,void *,unsigned,const char *,const char *);\nconst char *G_Cod1ActorPredictionInvoke(const struct GscActorMethodRequest *,uint64_t,void *,int *);')])
    game_note="""int G_Cod1GamePredictionNote(const GscActorMethodRequest *q,uint64_t generation,void *context,
                              unsigned count,const char *event,const char *payload) {
    GscActorMethodGameCall *c=gscPredictionCall;
    return c && c==context && c->checked && q==c->request &&
        generation==GscActorMethodFrame() && GscActorMethodGameScope(c) &&
        gsc_session_actor_method_note(c->session,q,c->current,c->context,count,event,payload);
}"""
    apply(host('methods_game'),[
        ('static int GscActorMethodGameInvoke(',game_note+'\n\nstatic int GscActorMethodGameInvoke('),
        ('request->method == GSC_ACTOR_END_PREDICTION) {','request->method == GSC_ACTOR_END_PREDICTION ||\n        request->method == GSC_ACTOR_PREDICT_ANIM) {'),
        ('G_Cod1ActorPredictionInvoke(request,frame,&call);','G_Cod1ActorPredictionInvoke(request,frame,&call,&reply.integer);'),
        ('reply.kind=GSC_ACTOR_METHOD_RESULT_VOID;', 'reply.kind=request->method==GSC_ACTOR_PREDICT_ANIM ?\n            GSC_ACTOR_METHOD_RESULT_INTEGER : GSC_ACTOR_METHOD_RESULT_VOID;')])
    invoke="""    if(step) {
        if(resources!=ActorPredictionResources())return "PredictAnim clip resources changed";
        if(!topology || G_Cod1ActorReserveSettled()) {
            if(!ActorReservePhysical(r,frame,&after,&topologyAfter) ||
               topology!=topologyAfter || memcmp(&first,&after,sizeof(first)))return "PredictAnim phase changed";
            if(!topology) {
                *resume=0;
                return NULL;
            }
        } else if(cod1ActorReserve.record!=r || cod1ActorReserve.topology!=topology ||
                  memcmp(&first,&cod1ActorReserve.phase,sizeof(first)))return "PredictAnim reserve changed";
        /* The reserved path rechecks the physical owner in ActorReserveClock. */
        return ActorPredictionStep(r,q,frame,context,resume)?NULL:"PredictAnim step refused";
    }"""
    apply(host('reserve'),[
        ('/* The receiver can be', 'static uint64_t ActorPredictionResources(void);\nstatic int ActorPredictionStep(C1GARecord *,const GscActorMethodRequest *,uint64_t,void *,int *);\n\n/* The receiver can be'),
        ('G_Cod1ActorPredictionInvoke(const GscActorMethodRequest *q,uint64_t frame,void *context) {',
         'G_Cod1ActorPredictionInvoke(const GscActorMethodRequest *q,uint64_t frame,void *context,int *resume) {'),
        ('    int begin;\n    if(!q ||', '    int begin,step;\n    uint64_t resources;\n    if(!resume || !q ||'),
        ('q->method!=GSC_ACTOR_END_PREDICTION) ||','q->method!=GSC_ACTOR_END_PREDICTION && q->method!=GSC_ACTOR_PREDICT_ANIM) ||'),
        ('    if(!begin && cod1ActorReserve.record!=r)', '''    step=q->method==GSC_ACTOR_PREDICT_ANIM;
    resources=step?ActorPredictionResources():0;
    if(step && !G_Cod1ActorReserveSettled() && cod1ActorReserve.record!=r)return "PredictAnim foreign reserve";
    if(!step && !begin && cod1ActorReserve.record!=r)'''),
        ('    if(!begin) {',invoke+'\n    if(!begin) {')])
    step="""#include "../../qcommon/cod1_xanim_clock.h"
/* Only a bound DObj may read the clock. Use the same retained metadata
 * as the normal clock, without selecting a movement controller or source. */
static uint64_t ActorPredictionResources(void) {
    return ActorLocomotionReady(cod1EntityEpoch)?cod1LocoResources.revision:0;
}

static int ActorPredictionLeaves(const C1GARecord *r) {
    C1ActorXAnimView view;
    unsigned n;
    if(!ActorXAnimClosureView(r,NULL,&view))return 0;
    for(n=ActorXAnimClosureFirst(&view);n<C1GA_COUNT;n=ActorXAnimClosureNext(&view,n)) {
        const c1XAnimRow_t *row=ActorXAnimViewRow(&view,n);
        unsigned branch=cod1GenericDefinitions[n].children;
        if(!row || r->notify->pending[n])return 0;
        if(!branch && (row->server.currentWeight || row->server.goalWeight || row->flag.token)) {
            const C1LocoLeaf *leaf=cod1LocoResources.leaf+n;
            const c1anm14Metadata_t *m=cod1LocoResources.metadata[n];
            if(!m || m!=leaf->metadata || m->magic!=C1ANM14_MAGIC ||
               !m->count || m->count>C1ANC14_MAX_NOTES || m->frequency!=cod1LocoResources.frequency[n] ||
               !leaf->root || leaf->root->magic!=C1AR14_MAGIC ||
               !leaf->body || leaf->body->magic!=C1AB14_MAGIC ||
               leaf->root->bones!=leaf->body->bones)return 0;
        }
        if(row->flag.token) {
            unsigned k=branch?row->flag.descendant:n;
            if(row->flag.token!=n+1 || !row->registrationGeneration ||
               row->registrationGeneration!=r->notify->generation[n] ||
               !ActorGenericName(r,n)[0] || k>=C1GA_COUNT)return 0;
            if(k && (!cod1LocoResources.metadata[k] || cod1GenericDefinitions[k].children ||
               (branch && !C1AGT14_Descendant(cod1GenericDefinitions,k,n))))return 0;
        }
    }
    return 1;
}

static int ActorPredictionStep(C1GARecord *r,const GscActorMethodRequest *q,uint64_t frame,
                               void *context,int *resume) {
    static const char end[128]="end";
    const cod1DObjSummary_t *model=&cod1Actors[r->lease.actorIndex].dobj.summary;
    C1ActorXAnim *o;
    c1XAnimTxn_t tx;
    c1agc14Step_t *packet;
    unsigned i;
    int ok=0,reserved=cod1ActorReserve.record==r;
    if(!model->topologySerial || model->modelCount>COD1_DOBJ_MODELS_MAX ||
       model->skippedCount>COD1_DOBJ_MODELS_MAX-model->modelCount ||
       !ActorDObjSummaryValid(model,model->modelCount+model->skippedCount) ||
       !ActorPredictionResources())return 0;
    o=reserved?cod1ActorReserve.owner:ActorXAnimAcquire(r);
    if(!o || !ActorReserveReady(r,o) || !ActorPredictionLeaves(r) ||
       !C1XAnimStart(&tx,&o->tree))return 0;
    packet=malloc(sizeof(*packet));
    if(!packet || !C1XAnimStep(&tx,cod1LocoResources.metadata,cod1LocoResources.frequency,
                               .05f,1,q->operand.notify,packet))goto done;
    for(i=0;i<packet->count;i++) {
        const c1agc14Event_t *e=packet->event+i;
        const char *payload=end;
        if(e->node>=C1GA_COUNT || e->notify!=e->node+1 || !r->notify->generation[e->node])goto done;
        if(e->leaf) {
            const c1anm14Metadata_t *m;
            if(e->leaf>=C1GA_COUNT || !(m=cod1LocoResources.metadata[e->leaf]) ||
               !e->payload || e->payload>m->count)goto done;
            payload=m->payload[e->payload-1];
        }
        if(!G_Cod1GamePredictionNote(q,frame,context,packet->count,
                                      ActorGenericName(r,e->node),payload))goto done;
    }
    if(reserved) {
        if(!ActorReserveClock(r,frame,&tx))goto done;
    } else {
        /* Playback after End uses the same step. It neither snapshots nor
         * rolls back a tree and cannot create or retire registrations. */
        for(i=0;i<tx.count;i++) {
            const c1XAnimChange_t *e=tx.changes+i;
            unsigned n=e->ordinal;
            if(n>=C1GA_COUNT || !e->present || e->created || r->notify->pending[n] ||
               e->row.flag.token!=r->notify->flags[n].token ||
               e->row.registrationGeneration!=r->notify->generation[n])goto done;
        }
        if(!C1XAnimApply(&tx))goto done;
        ActorXAnimFrameMirror(r,&tx,0);
        o->importedRevision=++r->revision;
    }
    *resume=packet->resume;
    ok=1;
done:
    C1XAnimDiscard(&tx);
    free(packet);
    return ok;
}"""
    apply(host('locomotion_resources'),[('#include "../../qcommon/cod1_xanim_clock.h"\n',''),('static int ActorLocomotionKernel46(',step+'\n\nstatic int ActorLocomotionKernel46(')])
    for name in ['frame_probe.c','session_probe.c','build_frame.cmd','extract.py','build_game.cmd','build_clip.cmd']:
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
