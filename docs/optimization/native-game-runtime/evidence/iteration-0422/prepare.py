"""Explicit Actor stop on the exact E0423 candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0422')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0421/candidate-src'
stage=w/'candidate-src'
game=Path('src')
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
        if x not in data:
            import re
            hits=re.findall(rb'\r?\n'.join(re.escape(part) for part in before.encode().split(b'\n')),data)
            assert len(hits)==1,(p,before[:60])
            x=hits[0]
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='aad21572ff3c4a24e4f4f834279fe9f6e78129bcaa0cf565cea654e05a5c73ca'
if not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
def create(name,text):
    p=game/name
    data=text.rstrip().encode()+b'\n'
    assert not (base/p).exists()
    if (stage/p).exists():assert (stage/p).read_bytes()==data
    (stage/p).write_bytes(data)

def body(path,start,end=''):
    raw=(base/game/path).read_text(encoding="utf-8")
    n=raw.index(start)
    return raw[n:raw.index(end,n) if end else len(raw)].rstrip()
v='game/gsc_host/g_cod1_actor_'
r=v+'scripted_record.inc'
j='game/cod1_gsc/'
vm=j+'gsc_vm_r243_scripted_start.inc'
bridge=j+'gsc_session_map_scripted_pair.inc'
apply(j+'gsc_fixture.c',[
 ('const void *active_scripted_start;', 'const void *active_scripted_start;GscActorScriptedStartHost r243_scripted_stop;'),
 ('static int entity_tree_invoke(','''static int r243_actor_stop_invoke(GscRuntime*,const Value*,uint64_t,int);
static int entity_tree_invoke('''),
 ('''            if(descriptor!=GSC_ENTITY_NORMAL_START)
                return rfail(r,line,"Actor stop requires AI stack and record ownership");''',
 '''            if(descriptor==GSC_ENTITY_NORMAL_STOP)
                return r243_actor_stop_invoke(r,receiver,serial,line);''')])
apply(j+'gsc_fixture.h',[('uint64_t gsc_runtime_scripted_start_owner(','''/* Dedicated map-only receiver. Stop uses the same immutable lease and
 * identity fields as start, with zero operands and a separate provider. */
int gsc_runtime_select_map_scripted_stop(GscRuntime*,const GscActorScriptedStartHost*);
uint64_t gsc_runtime_scripted_start_owner(''')])
old=body(vm,' memset(&l,0,sizeof(l));l.r=r;l.actor=actor;')
shared=old.split('done:\n --task')[0].replace('l.host=r->r243_scripted_start;', 'l.host=q.argc?r->r243_scripted_start:r->r243_scripted_stop;').replace('rfail(r,line,"native normal scripted start refused: %s",error)','rfail(r,line,q.argc?"native normal scripted start refused: %s":"native Actor stop refused: %s",error)').replace('"scripted start owner/context retired; actual effects retained"','"scripted operation owner/context retired; actual effects retained"')
apply(vm,[
 ('!memcmp(&r->r243_scripted_start,&l->host','!memcmp(l->q.argc?&r->r243_scripted_start:&r->r243_scripted_stop,&l->host'),
 (old,''' ok=r243_scripted_dispatch(r,task,&q,actor,line);
done:
 --task->host_entry_pins;return ok;
}'''),
 ('''static int r243_scripted_start_invoke(GscRuntime*r,const Value*receiver,const Value*args,int argc,int line){
 Value owned[6];GscActorScriptedPrefixRequest q;R243ScriptedStartLease l;Task*task;
 const char*end;char error[384];int i,accepted,ok=0;''','''int gsc_runtime_select_map_scripted_stop(GscRuntime*r,const GscActorScriptedStartHost*h){
 if(!r||!h||!animation_namespace_quiescent(r)||!r->program->entity_scripted_selected||
    !r->r243_scripted_start_enabled||r->r243_scripted_stop.invoke||
    runtime_private_overlap(r,h,sizeof(*h))||!h->invoke||h->invoke==r->r243_scripted_start.invoke)return 0;
 r->r243_scripted_stop=*h;return 1;
}
static int r243_scripted_dispatch(GscRuntime*r,Task*task,GscActorScriptedPrefixRequest*input,uint64_t actor,int line){
 R243ScriptedStartLease l;char error[384];int accepted,ok=0;
'''+shared.replace('q.argc','input->argc').replace('l.q=q;l.input=&q;', 'l.q=*input;l.input=input;').replace('l.host.user,&q,','l.host.user,input,')+'''done:
 return ok;
}
/* entity_tree_invoke validated arity and the live mixed receiver. The
 * execution certificate is still rechecked inside the pinned operation. */
static int r243_actor_stop_invoke(GscRuntime*r,const Value*receiver,uint64_t serial,int line){
 GscActorScriptedPrefixRequest q={0};Task*task=r->executing_task;int ok;
 if(!serial||!r->r243_scripted_stop.invoke||!task||task->host_entry_pins==UINT_MAX)
  return rfail(r,line,"Actor stop requires AI stack and record ownership");
 q.entity=receiver->entity;q.runtime_identity=r->array_token;
 q.catalog_identity=r->animation_namespace.identity;q.now_ms=r->now_ms;
 ++task->host_entry_pins;
 ok=r243_scripted_dispatch(r,task,&q,serial,line);
 --task->host_entry_pins;
 return ok;
}
static int r243_scripted_start_invoke(GscRuntime*r,const Value*receiver,const Value*args,int argc,int line){
 Value owned[6];GscActorScriptedPrefixRequest q;Task*task;
 const char*end;int i,ok=0;''')])
apply(j+'gsc_session.h',[('int gsc_session_select_map_scripted_pair(','''int gsc_session_select_map_scripted_stop(GscSession*,const GscActorScriptedStartHost*,char*,size_t);
int gsc_session_select_map_scripted_pair(''')])
apply(j+'gsc_session.c',[
 ('int r243_scripted_start_enabled;GscActorScriptedStartHost r243_scripted_start;',
  'int r243_scripted_start_enabled;GscActorScriptedStartHost r243_scripted_start,map_scripted_stop;'),
 ('return session_failed(s,"normal scripted start runtime binding refused",err,cap);','''return session_failed(s,"normal scripted start runtime binding refused",err,cap);
        if(s->map_scripted_stop.invoke){
            GscActorScriptedStartHost stop={s,session_map_stop_invoke};
            if(!gsc_runtime_select_map_scripted_stop(s->runtime,&stop))
                return session_failed(s,"Actor stop binding refused",err,cap);
        }''')])
apply(bridge,[
 ('!memcmp(&l->start,&s->r243_scripted_start,sizeof(l->start))','!memcmp(&l->start,l->logical.argc?&s->r243_scripted_start:&s->map_scripted_stop,sizeof(l->start))'),
 ('l->start=s->r243_scripted_start;', 'l->start=q->argc?s->r243_scripted_start:s->map_scripted_stop;'),
 ('static int session_map_start_invoke(', 'static int session_map_dispatch_record('),
 ('    ++session_start_sequence;', '    if(!l.start.invoke)return 0;\n    ++session_start_sequence;'),
 ('    return ok==1 && session_map_scripted_current(&l);\n}', '''    return ok==1 && session_map_scripted_current(&l);
}
static int session_map_start_invoke(void *u,const GscActorScriptedPrefixRequest *q,
        char *error,size_t cap,int(*current)(void*),void *ctx){
    return q&&q->argc==6&&session_map_dispatch_record(u,q,error,cap,current,ctx);
}
static int session_map_stop_invoke(void *u,const GscActorScriptedPrefixRequest *q,
        char *error,size_t cap,int(*current)(void*),void *ctx){
    return q&&!q->argc&&session_map_dispatch_record(u,q,error,cap,current,ctx);
}
int gsc_session_select_map_scripted_stop(GscSession*s,const GscActorScriptedStartHost*h,char*error,size_t cap){
    GscActorScriptedStartHost copy;
    if(!s||!h||(cap&&!error)||session_animation_namespace_private(s,h,sizeof(*h))||
       session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(h,sizeof(*h),error,cap)||
       s->busy||s->abort_requested||s->view.state!=GSC_SESSION_EMPTY||s->view.error[0]||s->program||s->runtime||
       !s->map_actor_animations_enabled||!s->r243_scripted_init_dependency_enabled||
       !s->r243_scripted_start_enabled||!s->r243_scripted_prefix_enabled||s->map_scripted_stop.invoke||
       !h->invoke||h->invoke==s->r243_scripted_start.invoke)return 0;
    copy=*h;
    if(!session_enter(s,error,cap))return 0;
    if(!session_animation_resources_current(s)||!session_actor_program_current(s)||
       !session_animation_resources_current(s)||memcmp(h,&copy,sizeof(copy)))
        return session_failed(s,"Actor stop provider retired",error,cap);
    s->map_scripted_stop=copy;s->busy=0;return 1;
}''')])
apply('game/g_cod1_actor_scripted_record.h',[('const GscActorScriptedStartHost*G_Cod1ActorDirectStartHost(void);','''const GscActorScriptedStartHost*G_Cod1ActorDirectStartHost(void);
const GscActorScriptedStartHost*G_Cod1ActorExplicitStopHost(void);''')])
apply(r,[
 ('static int ActorNormalUpdatePrivate(const void*,size_t);',read('storage.inc')+'\nstatic int ActorNormalUpdatePrivate(const void*,size_t);'),
 ('if(ActorNormalUpdatePrivate(p,n)||','if(ActorStopPrivate(p,n)||ActorNormalUpdatePrivate(p,n)||'),
 ('ActorNormalUpdateCancelOwner(owner);','ActorNormalUpdateCancelOwner(owner);\n if(actorStop.busy&&ActorRefEqual(&actorStop.lease.entity,owner))actorStop.cancelled=1;'),
 ('unsigned i;ActorNormalUpdateCancelAll();','unsigned i;ActorNormalUpdateCancelAll();if(actorStop.busy)actorStop.cancelled=1;'),
 ('if(g_debugMove.integer)G_Printf("[Foley start] entered','if(actorStop.busy){actorStop.cancelled=1;return 0;}\n if(g_debugMove.integer)G_Printf("[Foley start] entered'),
 ('static int ActorNormalUpdateScope(',read('stop.inc')+'\nstatic int ActorNormalUpdateScope('),
 ('if(!ActorControllerProviderEnter(C1CP_RECORD_UPDATE,','if(actorStop.busy){actorStop.cancelled=1;return 0;}\n if(!ActorControllerProviderEnter(C1CP_RECORD_UPDATE,')])
frame=v+'face_frame.inc'
old=body(frame,'static int ActorFaceFrameCommit(C1FaceFrameCall','int G_Cod1ActorFaceClockSelect(')
assert old.endswith('return 1;\n}')
guard=' if(!ActorFaceFrameReadCurrent(c)||!ActorFaceFrameClosure(&c->stage))return 0;'
assert old.count(guard)==1
apply(frame,[(old,old.replace('static int ActorFaceFrameCommit','static void ActorFaceFramePublishStage').replace(guard+'\n','').replace('Publish(c,next);\n return 1;','Publish(c,next);')+'''
static int ActorFaceFrameCommit(C1FaceFrameCall *c,const C1FaceFrame *next){
'''+guard+'''
 ActorFaceFramePublishStage(c,next);return 1;
}''')])
ctrl=v+'scripted_controller.inc'
apply(ctrl,[
 ('int busy,cancelled,checking,kind,now;', 'int busy,cancelled,checking,kind,now,replacing9;'),
 ('static int ActorControllerStateCallback(',read('exit.inc')+'\nstatic int ActorControllerStateCallback('),
 (''' if(related==9 && state==9 && InstructorReplaceRow(o,a)){
  if(phase==COD1_ACTOR_STATE_EXIT){*out=0;return 1;}
  if(phase==COD1_ACTOR_STATE_ENTER){ActorControllerRouteEmptyEnter(a);a->scriptedController.force250=1;*out=0;return 1;}
 }
 if(!ActorControllerFreshDomain(a)&&!TrainingJumperLanding(o,a)){''',
 ''' if(o->replacing9){
  if(related!=9||state!=9||o->kind!=C1CTRL_SELECT)return 0;
  if(phase==COD1_ACTOR_STATE_EXIT){
   if(!o->recordPointerBefore||!ActorControllerExitNine(o))return 0;
   *out=0;return 1;
  }
  if(phase!=COD1_ACTOR_STATE_ENTER||o->recordPointerBefore||
     cod1NormalRecords[o->lease.actorIndex]||a->scriptedAux.record!=FRESH_AUX_EMPTY)return 0;
  o->replacing9=0;
 }else if(!ActorControllerFreshDomain(a)&&!TrainingJumperLanding(o,a)){'''),
 ('''  /* Exact native NULL-record branch. No notify/unref/NamedCancel or fakefree. */
  if(cod1NormalRecords[o->lease.actorIndex]||a->scriptedAux.record!=FRESH_AUX_EMPTY)return 0;''','''  if(!ActorControllerExitNine(o))return 0;'''),
 ('''  cb.context=o;cb.invoke=ActorControllerStateCallback;
  if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb) || actual.top!=1 || actual.stack[1]!=9 ||''',
 '''  /* The caller above still validates the complete replacement domain. */
  o->replacing9=1;cb.context=o;cb.invoke=ActorControllerStateCallback;
  if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb) || o->replacing9 ||
     o->recordPointerBefore || actual.top!=1 || actual.stack[1]!=9 ||'''),
 ('''  cod1NormalRecords[o->lease.actorIndex]=NULL;free(o->recordPointerBefore);o->recordPointerBefore=NULL;
  a->scriptedAux.record=FRESH_AUX_EMPTY;++a->scriptedAux.revision;''','')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
