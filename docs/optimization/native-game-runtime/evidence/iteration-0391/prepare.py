"""Prepare the E0393 frame ownership candidate over the exact E0392 layer."""
from pathlib import Path
import hashlib,json,shutil

w=Path('build/native-game-runtime/iteration-0391')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0390/candidate-src'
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
    assert aggregate(source)['sha256']=='51e6318df8253f99c9f6948863766ba8c175e11fac9084cb40194aea590269b0'
    if not stage.exists():shutil.copytree(base,stage)
    apply('cod1_gsc/gsc_fixture.h',[
      ('uint64_t gsc_runtime_instance_identity(const GscRuntime *);','''uint64_t gsc_runtime_instance_identity(const GscRuntime *);
int gsc_runtime_actor_frame_current(const GscRuntime *,const GscProgram *,uint64_t,uint64_t,int);''')])
    apply('cod1_gsc/gsc_vm_r237_frame_buckets.inc',[
      ('int gsc_runtime_r237_frame_view(','''/* A synchronous observer only. The caller still owns the method lease,
 * the receiver and the final post-callback test. No task enumeration. */
int gsc_runtime_actor_frame_current(const GscRuntime *r,const GscProgram *program,
                                    uint64_t runtime,uint64_t generation,int logical) {
    return runtime && generation && gsc_runtime_r237_frame_buckets_selected(r) &&
        r->program==program && r->array_token==runtime && r->now_ms==logical &&
        r->r237_frame_open && r->r237_frame_generation==generation &&
        r->executing_task && r->executing_task->status!=TASK_DEAD &&
        r237_owner_current(r,r237_owner_stamp(r));
}
int gsc_runtime_r237_frame_view(''')])
    apply('cod1_gsc/gsc_session.h',[
      ('int gsc_session_r237_frame_view(','''int64_t gsc_session_actor_frame_origin(const GscSession *,uint64_t,uint64_t,uint64_t,int);
int gsc_session_r237_frame_view(''')])
    apply('cod1_gsc/gsc_session_actor_methods.inc',[
      ('static int session_actor_method_invoke(','''/* No Session snapshot, aggregate counters or map callbacks on this path. */
int64_t gsc_session_actor_frame_origin(const GscSession *s,uint64_t id,uint64_t runtime,
                                    uint64_t generation,int now) {
    if(!s || !id || !s->busy || s->abort_requested || s->view.error[0] ||
       s->view.session_id!=id || s->view.state!=GSC_SESSION_RUNNING ||
       !s->program || !s->runtime || !s->r237_frame_buckets_enabled ||
       s->view.origin_host_ms<0 || s->view.origin_host_ms>now || s->view.last_host_ms!=now ||
       s->view.logical_ms!=(int64_t)now-s->view.origin_host_ms ||
       !gsc_runtime_actor_frame_current(s->runtime,s->program,runtime,generation,s->view.logical_ms))return -1;
    return s->view.origin_host_ms;
}

static int session_actor_method_invoke(''')])
    apply('g_cod1_actor_read_phase.h',[
      ('int G_Cod1GscActorReadPhase(','''int G_Cod1ScriptFrameEntered(void);
int G_Cod1ActorReserveSettled(void);
int G_Cod1GscReservePhase(uint64_t runtime,uint64_t generation,cod1ActorReadPhase_t *out);
int G_Cod1GscActorReadPhase(''')])
    apply('gsc_host/g_cod1_native_thread_frame.inc',[
      ('int G_Cod1GscActorReadPhase(','''/* Reserve operations require a running task in the matching physical slice.
 * A suspended cursor alone cannot qualify. This receipt is not a VM permit. */
int G_Cod1GscReservePhase(uint64_t runtime,uint64_t generation,cod1ActorReadPhase_t *out) {
    cod1ActorReadPhase_t p;
    if(!out || !G_Cod1ScriptFrameEntered() || !gscTestSession || !gscTestId ||
       gscTestStopRequested || gscTestCompleted || !gscTestMapEpoch ||
       gscTestMapEpoch!=G_Cod1EntityMapEpoch() || gscFrameCursor.stage!=GSC_FRAME_NATIVE ||
       gscFrameCursor.sessionId!=gscTestId || gscFrameCursor.generation!=generation ||
       gscFrameCursor.nativeStage<NATIVE_TRIGGERS || gscFrameCursor.nativeStage>NATIVE_EXCLUSIVE)return 0;
    memset(&p,0,sizeof(p));
    p.origin=gsc_session_actor_frame_origin(gscTestSession,gscTestId,runtime,generation,level.time);
    if(p.origin<0)return 0;
    p.instance=gscTestSession; p.session=gscTestId; p.epoch=gscTestMapEpoch; p.generation=generation;
    p.now=level.time; p.previousTime=level.previousTime; p.gameFrame=level.framenum;
    p.logical=(int)(level.time-p.origin); p.nativeStage=gscFrameCursor.nativeStage;
    *out=p;
    return 1;
}
int G_Cod1GscActorReadPhase(''')])
    apply('g_main.c',[
      ('#include "g_cod1_entity_host.h"','#include "g_cod1_entity_host.h"\n#include "g_cod1_actor_read_phase.h"'),
      ('static unsigned g_frameSliceStart,g_frameSliceBudget;', '''static unsigned g_frameSliceStart,g_frameSliceBudget;
static int g_scriptSliceEntered;
int G_Cod1ScriptFrameEntered(void) {
    return g_scriptSliceEntered && g_frameSliceStage==G_FRAME_SCRIPT &&
        g_frameSliceTime==level.time && !level.spawning && !level.restarted &&
        g_gametype.integer==GT_SINGLE_PLAYER;
}
static int G_ReserveBoundary(void) {
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    if(!G_Cod1ActorReserveSettled()) {
        G_Error("Actor prediction left open or retired at GAME boundary");
        return 0;
    }
#endif
    return 1;
}
static int G_RunScriptSlice(int now,int (*expired)(void)) {
    int done;
    if(g_scriptSliceEntered || g_frameSliceStage!=G_FRAME_SCRIPT || now!=g_frameSliceTime) {
        G_Error("Invalid GAME script slice entry");
        return 0;
    }
    g_scriptSliceEntered=1;
    done=G_Cod1GscTestRunFrameSlice(now,expired);
    g_scriptSliceEntered=0;
    /* An unfinished slice is not the end of the logical tick. */
    return done && G_ReserveBoundary();
}'''),
      ('        if (arg0 == 1) G_Cod1ActorPublishAnimClocks();','''        if ((arg0 == 1 || arg0 == 2) && !G_ReserveBoundary()) return 0;
        if (arg0 == 1) G_Cod1ActorPublishAnimClocks();'''),
      ('        done = G_Cod1GscTestRunFrameSlice(levelTime,g_frameSliceBudget ? G_FrameSliceExpired : NULL);',
       '        done = G_RunScriptSlice(levelTime,g_frameSliceBudget ? G_FrameSliceExpired : NULL);'),
      ('    g_frameSliceStage = G_FRAME_CLOSED;\n    C1FP35_End(C1FP35_GAME_POST,profilePart,1);',
       '    if (!G_ReserveBoundary()) return COD1_FRAME_MORE;\n    g_frameSliceStage = G_FRAME_CLOSED;\n    C1FP35_End(C1FP35_GAME_POST,profilePart,1);'),
      ('\tg_frameSliceStage = G_FRAME_CLOSED;\n#if defined(COD1_GSC_TEST_WIP)', '\tg_scriptSliceEntered = 0;\n\tg_frameSliceStage = G_FRAME_CLOSED;\n#if defined(COD1_GSC_TEST_WIP)'),
      ('\tg_frameSliceStage = G_FRAME_CLOSED;\n\tG_Cod1RngOwnerEnd();','\tg_scriptSliceEntered = 0;\n\tg_frameSliceStage = G_FRAME_CLOSED;\n\tG_Cod1RngOwnerEnd();')])
    apply('gsc_host/g_cod1_actor_reserve.inc',[
      ('static int ActorReserveApply(C1GARecord *r,uint64_t frame,c1XAnimTxn_t *tx) {',
       'static int ActorReserveApply(C1GARecord *r,uint64_t frame,c1XAnimTxn_t *tx,int clockOnly) {'),
      ('        unsigned n=tx->changes[i].ordinal;\n        if(n>=C1GA_COUNT || r->notify->pending[n] ||',
       '''        const c1XAnimChange_t *e=tx->changes+i;
        unsigned n=e->ordinal;
        if(n>=C1GA_COUNT || r->notify->pending[n] ||
           (clockOnly && e->present && (e->row.flag.token!=r->notify->flags[n].token ||
            e->row.registrationGeneration!=r->notify->generation[n])) ||'''),
      ('ActorReserveApply(edit->stage,edit->reserveFrame,&edit->tx);',
       'ActorReserveApply(edit->stage,edit->reserveFrame,&edit->tx,0);'),
      ('    C1GARecord *record;', '''    cod1ActorReadPhase_t phase;
    uint64_t topology;
    int revoked;
    C1GARecord *record;'''),
      ('static int ActorReserveCurrent(','''int G_Cod1ActorReserveSettled(void) {
    return !cod1ActorReserve.record && !cod1ActorReserve.revoked;
}

/* Revalidate the actual pool pair before reading the model. A missing DObj
 * has no topology and does not create one. Clip stepping owns that check. */
static int ActorReservePhysical(const C1GARecord *r,uint64_t generation,
                                cod1ActorReadPhase_t *phase,uint64_t *topology) {
    const cod1ActorRecord_t *actor;
    if(!cod1EntityReady || !ActorLeaseValid(&r->lease) ||
       r->lease.kind!=COD1_ACTOR_LEASE_ACTOR ||
       !G_Cod1GscReservePhase(r->runtime,generation,phase) ||
       phase->epoch!=r->lease.entity.epoch)return 0;
    actor=cod1Actors+r->lease.actorIndex;
    if(!actor->nativeDataInitialized || actor->modelBusy || actor->modelMethodBusy ||
       actor->spatial.busy || actor->dobj.busy ||
       (actor->dobj.present && !actor->dobj.summary.topologySerial))return 0;
    *topology=actor->dobj.present?actor->dobj.summary.topologySerial:0;
    return 1;
}

static int ActorReserveCurrent('''),
      ('    return s->record && s->record==r', '''    cod1ActorReadPhase_t phase;
    uint64_t topology;
    return !s->revoked && s->record && s->record==r'''),
      ('        s->treeRevision==s->owner->tree.revision;', '''        s->treeRevision==s->owner->tree.revision &&
        ActorReservePhysical(r,frame,&phase,&topology) && topology==s->topology &&
        !memcmp(&phase,&s->phase,sizeof(phase));'''),
      ('    if(s->record || !frame || !ActorReserveReady(r,o) || !ActorXAnimClosureView(r,NULL,&view) ||',
       '''    if(!G_Cod1ActorReserveSettled() || !frame || !ActorReserveReady(r,o) ||
       !ActorReservePhysical(r,frame,&s->phase,&s->topology) || !ActorXAnimClosureView(r,NULL,&view) ||'''),
      ('    if(cod1ActorReserve.owner==cod1ActorXAnim+index)ActorReserveClear();','''    if(cod1ActorReserve.owner==cod1ActorXAnim+index) {
        ActorReserveClear();
        /* Deletion is not a matching End. Only the map reset clears this. */
        cod1ActorReserve.revoked=1;
    }''')])
    apply('gsc_host/g_cod1_actor_face_frame.inc',[
      ('''    if(!ActorReserveCurrent(r,frame) || !tx || tx->failed ||
       tx->tree!=&cod1ActorReserve.owner->tree || tx->revision!=tx->tree->revision)return 0;
    for(i=0;i<tx->count;i++) {
        const c1XAnimChange_t *e=tx->changes+i;
        unsigned n=e->ordinal;
        if(n>=C1GA_COUNT || (e->present && (e->row.flag.token!=r->notify->flags[n].token ||
           e->row.registrationGeneration!=r->notify->generation[n])))return 0;
    }
    if(!ActorReserveApply(r,frame,tx))return 0;''',
       '''    /* One final owner check. Apply validates clock registrations in
     * the same pass that records the touched cells, without callbacks. */
    if(!ActorReserveApply(r,frame,tx,1))return 0;''')])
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
