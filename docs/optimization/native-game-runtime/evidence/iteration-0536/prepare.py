from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0536')
prev=w.parent/'iteration-0535'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0535/BUILD_INPUTS.json').read_bytes())
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1939
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit(v+'gsc_session.c',
 ("struct GscSession { int actor_graph_query,actor_graph_check_busy;",
  '''struct GscSession {
    GscEntityRef actor_graph_source;
    uint64_t actor_graph_serial;
    int actor_graph_host,actor_graph_cancelled;
    int actor_graph_query,actor_graph_check_busy;'''))
edit(v+'gsc_session.h',
 ("} GscSessionActorBootstrapHost;",
  '''    /* Optional paired GAME provider for an issued dynamic Actor only. */
    int (*spawn_target)(GscSession *,uint64_t,uint64_t,const GscEntityRef *,const char *,GscActorBootstrapNodeTarget *);
    int (*spawn_target_end)(GscSession *,uint64_t,uint64_t,const GscEntityRef *,int);
} GscSessionActorBootstrapHost;
int gsc_session_spawn_node_target(GscSession *,uint64_t,const GscEntityRef *,const GscEntityRef *,
    uint64_t,int,const char *,GscActorBootstrapNodeTarget *);'''))
edit(v+'gsc_session_actor_bootstrap.inc',
 ("    if((copy.node_target!=NULL)",
  '''    if((copy.spawn_target!=NULL)!=(copy.spawn_target_end!=NULL))
        return session_reject(error,cap,"dynamic graph query requires its paired pure finish");
    if((copy.node_target!=NULL)'''))
edit(v+'gsc_session_actor_graph.inc',
 ("GscEntityRef row,owned;GscActorBootstrapNodeTarget value;",
  "GscEntityRef row,owned;GscActorBootstrapNodeTarget value,reply;"),
 (''' memset(&value,0,sizeof(value));
 ok=gsc_session_actor_graph_current(s,l->id,receipt,&row)&&
  (called=1,s->actor_bootstrap.node_target(s->actor_bootstrap.user,s,l->id,receipt,&row,text,&value))==1&&''',
  ''' memset(&reply,0,sizeof(reply));
 ok=gsc_session_actor_graph_current(s,l->id,receipt,&row)&&
  (called=1,s->actor_bootstrap.node_target(s->actor_bootstrap.user,s,l->id,receipt,&row,text,&reply))==1;
 memcpy(&value,&reply,sizeof(value));
 ok=ok&&'''),
 ("gsc_session_actor_graph_current(s,l->id,receipt,&row)&&session_actor_ref_same(&row,input);",
  '''gsc_session_actor_graph_current(s,l->id,receipt,&row)&&session_actor_ref_same(&row,input)&&
  !memcmp(&value,&reply,sizeof(value));'''),
 (" ok=ok&&finished==1&&!s->abort_requested&&!s->view.error[0]&&s->runtime==l->runtime&&",
  ''' ok=ok&&finished==1&&!memcmp(&value,&reply,sizeof(value))&&session_actor_ref_same(&owned,&row)&&
  !memcmp(text,expected,sizeof(text))&&!s->abort_requested&&!s->view.error[0]&&s->runtime==l->runtime&&'''),
 ("int gsc_session_actor_graph_current(",
  '''/* The two scopes share only a read-only graph pin. The placed scope
 * still requires the live startup facade at logical zero. The dynamic scope
 * requires the certificate already issued by the actual aitype return. */
static int session_actor_graph_scope(GscSession*s,uint64_t id,const GscEntityRef*row){
 GscEntityRef source;
 if(s->actor_graph_query==1)return s->actor_bootstrap_running&&!s->actor_construct_running&&!s->view.logical_ms;
 if(s->actor_graph_query!=2||s->actor_bootstrap_running||s->actor_construct_running||
    !s->actor_graph_serial||s->actor_graph_cancelled||!s->actor_graph_program)return 0;
 source=s->actor_graph_source;
 return s->view.last_host_ms==s->actor_graph_host&&
    gsc_session_running_at(s,id,s->view.logical_ms,s->actor_graph_host)&&
    gsc_session_spawn_issued_owner_program(s,id,&source,row,s->actor_graph_serial)==s->actor_graph_program;
}
int gsc_session_actor_graph_current('''),
 ("!s->busy||!s->actor_bootstrap_running||s->actor_construct_running||!s->actor_graph_query||",
  "!s->busy||!session_actor_graph_scope(s,id,row)||"),
 ("s->view.state!=GSC_SESSION_RUNNING||s->view.logical_ms||",
  "s->view.state!=GSC_SESSION_RUNNING||"),
 ("s->busy&&s->actor_bootstrap_running&&s->actor_graph_query&&s->view.state==GSC_SESSION_RUNNING&&",
  "s->busy&&session_actor_graph_scope(s,id,row)&&s->view.state==GSC_SESSION_RUNNING&&"),
 (''' *out=value;return 1;
}''',
  ''' *out=value;return 1;
}

/* No scheduler entry, no graph mutation or new owner grant. GAME supplies
 * this pair at bootstrap admission. It is not a script-selected callback. */
int gsc_session_spawn_node_target(GscSession*s,uint64_t id,const GscEntityRef*source,
 const GscEntityRef*owner,uint64_t serial,int host,const char*name,GscActorBootstrapNodeTarget*out){
 GscEntityRef src,row,owned;GscActorBootstrapNodeTarget value={0},reply={0};GscRuntime*runtime;
 char text[128],expected[128],original[128];uint64_t receipt,program;
 int called=0,ok,finished;
 if(!s)return 0;
 if(s->actor_graph_query==2){s->actor_graph_cancelled=1;return 0;}
 if(!source||!owner||!serial||host<0||!name||!out||
    !gsc_session_spawn_entry_storage_separate(s,source,sizeof(*source))||
    !gsc_session_spawn_entry_storage_separate(s,owner,sizeof(*owner))||
    !gsc_session_spawn_entry_storage_separate(s,name,128)||
    !gsc_session_spawn_entry_storage_separate(s,out,sizeof(*out))||
    session_actor_overlap(out,sizeof(*out),source,sizeof(*source))||
    session_actor_overlap(out,sizeof(*out),owner,sizeof(*owner))||
    session_actor_overlap(out,sizeof(*out),name,128))return 0;
 src=*source;row=*owner;owned=row;
 if(!s->actor_bootstrap_enabled||s->actor_bootstrap_running||s->actor_construct_running||
    !s->actor_bootstrap.spawn_target||!s->actor_bootstrap.spawn_target_end||
    s->node_graph_pin||s->actor_graph_query||s->actor_graph_check_busy||
    !(receipt=s->node_graph_receipt)||s->node_graph_id!=id||!s->node_graph_retire||
    s->view.last_host_ms!=host||!gsc_session_running_at(s,id,s->view.logical_ms,host)||
    !(program=gsc_session_spawn_issued_owner_program(s,id,&src,&row,serial))||
    !session_actor_name(name,text))return 0;
 runtime=s->runtime;memcpy(expected,text,sizeof(text));
 s->node_graph_pin=receipt;s->node_graph_pin_id=id;
 s->actor_graph_query=2;s->actor_graph_row=row;s->actor_graph_program=program;
 s->actor_graph_source=src;s->actor_graph_serial=serial;s->actor_graph_host=host;s->actor_graph_cancelled=0;
 ok=gsc_session_actor_graph_current(s,id,receipt,&row)&&
    (called=1,s->actor_bootstrap.spawn_target(s,id,receipt,&row,text,&reply))==1;
 /* The provider never receives the owned copy. Verify its borrowed
  * value through all later validation and the paired cancellation. */
 memcpy(&value,&reply,sizeof(value));
 ok=ok&&
    (value.status==1||value.status==2)&&gsc_session_actor_graph_current(s,id,receipt,&row)&&
    !memcmp(&value,&reply,sizeof(value))&&
    !memcmp(text,expected,sizeof(text))&&session_actor_name(name,original)&&!memcmp(original,expected,sizeof(original))&&
    session_actor_ref_same(&row,&owned)&&session_actor_ref_same(&row,owner)&&session_actor_ref_same(&src,source);
 /* End receives the original identity even when a borrowed argument was
  * mutated. Only pure checks follow the final GAME cancellation fence. */
 finished=called?s->actor_bootstrap.spawn_target_end(s,id,receipt,&owned,ok):0;
 ok=ok&&finished==1&&!memcmp(&value,&reply,sizeof(value))&&!s->abort_requested&&!s->view.error[0]&&s->runtime==runtime&&s->busy&&
    s->node_graph_pin==receipt&&s->node_graph_pin_id==id&&s->node_graph_receipt==receipt&&
    s->node_graph_id==id&&session_actor_ref_same(&owned,&row)&&session_actor_ref_same(&row,owner)&&
    session_actor_ref_same(&src,source)&&!memcmp(text,expected,sizeof(text))&&
    session_actor_name(name,original)&&!memcmp(original,expected,sizeof(original))&&
    session_actor_graph_scope(s,id,&row);
 s->actor_graph_query=s->actor_graph_host=s->actor_graph_cancelled=0;
 s->actor_graph_serial=s->actor_graph_program=s->node_graph_pin=s->node_graph_pin_id=0;
 memset(&s->actor_graph_row,0,sizeof(s->actor_graph_row));memset(&s->actor_graph_source,0,sizeof(s->actor_graph_source));
 if(!ok)return 0;
 *out=value;return 1;
}'''))

edit(h+'g_cod1_actor_entity_goal.inc',
 ('''    static const unsigned oppositeTeam[5]={0,2,1,0,0};
    cod1ActorLease_t owner,observed;''',
  "    cod1ActorLease_t owner;"),
 ('''    const gentity_t *target;
''',
  ""),
 ('''    target=g_entities+request->target.slot;
''',
  ""),
 ('''        index=cod1SentientByEntity[request->target.slot];
        if(index){
            const Cod1ObservationTarget *binding;
            if(index>COD1_SENTIENT_CAPACITY ||
               !ActorPerceptionMemberLease(cod1Sentients+index-1,&observed) ||
               !ActorRefEqual(&observed.entity,&request->target))goto done;
            if(sentient->defaults.team>=5)goto done;
            if(oppositeTeam[sentient->defaults.team]!=cod1Sentients[index-1].defaults.team &&
               actor->defaults.allocation.followmin<=actor->defaults.allocation.followmax){
                EntityError(error,capacity,"setgoalentity requires native follow-node selection");
                goto done;
            }
            binding=actor->observationTargets+index-1;
            if(binding->serial && (binding->serial!=observed.serial ||
               !ActorRefEqual(&binding->owner,&observed.entity)))goto done;
            observation=actor->observations.row[index-1].word;
        }
    }
    /* 73B1D reads the target client. With no client 73B3D reads the
     * receiver entity origin, including when the target is another actor. */
    position=target->client?target->client->ps.origin:g_entities[owner.entity.slot].r.currentOrigin;
    if(!isfinite(position[0]) || !isfinite(position[1]) || !isfinite(position[2]))goto done;
''',
  '''    }
    if(!ActorEntityGoalData(actor,sentient,&request->target,&observation,&position,error,capacity))goto done;
'''),
 ("    memcpy(sentient->rawGoal.position,position,12);",
  "    if(position!=sentient->rawGoal.position)memcpy(sentient->rawGoal.position,position,12);"),
 ("/* Public Sentient method",
  '''/* 73810 copies five words from this observer\'s row for the target slot.
 * 73A80 then chooses direct position, existing position, or a real follow
 * search. This helper is pure and must be used after the last callback.
 * Both callers already excluded claims, active paths and repeated owners. */
static int ActorEntityGoalData(const cod1ActorRecord_t *actor,const cod1SentientRecord_t *sentient,
 const GscEntityRef *ref,const uint32_t **observation,const float **position,char *error,size_t capacity){
    static const unsigned oppositeTeam[5]={0,2,1,0,0};
    const gentity_t *target;
    cod1ActorLease_t observed;
    unsigned index;
    if(!G_Cod1EntitySameAllocation(ref)||!G_Cod1EntitySameAllocation(&sentient->owner))return 0;
    target=g_entities+ref->slot;index=cod1SentientByEntity[ref->slot];*observation=NULL;
    *position=target->client?target->client->ps.origin:g_entities[sentient->owner.slot].r.currentOrigin;
    if(actor&&index){
        const Cod1ObservationTarget *binding;
        unsigned team=sentient->defaults.team;
        if(index>COD1_SENTIENT_CAPACITY||team>=5||
           !ActorPerceptionMemberLease(cod1Sentients+index-1,&observed)||
           !ActorRefEqual(&observed.entity,ref))return 0;
        binding=actor->observationTargets+index-1;
        if(binding->serial&&(binding->serial!=observed.serial||
           !ActorRefEqual(&binding->owner,&observed.entity)))return 0;
        *observation=actor->observations.row[index-1].word;
        if(oppositeTeam[team]!=cod1Sentients[index-1].defaults.team&&
           actor->defaults.allocation.followmin<=actor->defaults.allocation.followmax){
            if(team!=4){
                EntityError(error,capacity,"entity target requires native follow-node selection");return 0;
            }
            /* 73AE1 skips search for team 4. With no node4c, 73AF4
             * returns without replacing the existing goal by client pose. */
            *position=sentient->rawGoal.position;
        }
    }
    return isfinite((*position)[0])&&isfinite((*position)[1])&&isfinite((*position)[2]);
}
/* Public Sentient method'''))
edit(h+'g_cod1_actor_registry.inc',
 ("One-shot numeric target prefix",
  "One-shot dynamic target prefix"),
 ("int numericTargetApplied;",
  "int dynamicTargetApplied,targetAttempted;"))
edit(h+'g_cod1_actor_observation.inc',
 ("a->numericTargetApplied",
  "a->dynamicTargetApplied"),
 (" * returned-INIT caller. Completion here means these native paths returned;",
  ''' * returned-INIT caller or the pre-INIT masked node branch at 73941.
 * Completion here means these native paths returned;'''))
pos=h+'g_cod1_actor_postinit_position.inc'
edit(pos,
 (block(pos,'/* Factory/source/lease checks','/* Original INIT follows'),'''static int ActorDynamicPostinitTarget(GscSession *,uint64_t,const GscEntityRef *,
 const cod1ActorLease_t *,char *,size_t);
'''),
 ("a->numericTargetApplied",
  "a->targetAttempted||a->dynamicTargetApplied||a->placedTargetApplied"),
 ("\"spawn INIT requires completed position and unused numeric target prefix\"",
  "\"spawn INIT requires completed position and unused target prefix\""),
 (''' if(g_entities[lease.entity.slot].target&&!ActorSpawnNumericTarget(a,&lease)){
    EntityError(error,cap,"spawn target736A0 requires supported finite numeric empty-path target; named target remains open");return 0;}''',
  " if(!ActorDynamicPostinitTarget(s,id,&src,&lease,error,cap))return 0;"))

boot=h+'g_cod1_actor_bootstrap_host.inc'
end='host.node_target_end=Cod1ActorPrefixNodeTargetEnd;}'
assert read(base/boot).count(end)==2
next_end='''host.node_target_end=Cod1ActorPrefixNodeTargetEnd;
        host.spawn_target=G_Cod1NodeGraphActorTarget;host.spawn_target_end=G_Cod1NodeGraphActorTargetEnd;}'''
def file_edit(name,repl):
    t=repl
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
file_edit(boot,read(base/boot).replace(end,next_end))
file_edit(h+'g_cod1_actor_postinit_placed_target.inc',inc('target.inc'))

edit(h+'g_cod1_actor_spawn_factory.inc',
 ("/* Common Actor factory for both original wrappers. Full hostile AI/deferred INIT/named target",
  "/* Common Actor factory for both original wrappers. Full hostile AI/deferred INIT/follow search"),
 ("static void ActorFactoryTicket(",
  '''static int ActorFactoryTargetCurrent(GscSession*s,uint64_t id,const GscEntityRef*source,const cod1ActorLease_t*l){
 const C1ActorFactory*f=&cod1ActorFactory;
 /* An independently issued Session entry remains valid in the absence of
  * a GAME wrapper. If this factory owns one, require that exact operation. */
 if(!f->phase&&!f->busy)return 1;
 return f->session==s&&f->id==id&&f->operation&&f->operation==cod1ActorFactorySerial&&
    ActorRefEqual(source,&f->request.spawner)&&ActorRefEqual(&f->allocation,&l->entity)&&
    f->lease.serial==l->serial&&ActorFactoryPrepareCurrent(&cod1ActorFactory);
}
static void ActorFactoryTicket('''),
 (''' if(!ActorFactoryPrepareCurrent(f)||born.prefix.inherited.entry.status!=GSC_ENTITY_ENTRY_RETURNED||
    !ActorLeaseValid(&f->lease)||!G_Cod1ActorSpawnPostinitPositionSession(s,id,&q.spawner,&lease)||
    !ActorFactoryPrepareCurrent(f)||!G_Cod1ActorSpawnPostinitSession(s,id,&q.spawner,&lease,&run,error,cap)||''',
  ''' if(!ActorFactoryPrepareCurrent(f)||born.prefix.inherited.entry.status!=GSC_ENTITY_ENTRY_RETURNED||
    !ActorLeaseValid(&f->lease)){
    EntityError(error,cap,"spawn requires its returned aitype and current Actor");goto failed;
 }
 if(!G_Cod1ActorSpawnPostinitPositionSession(s,id,&q.spawner,&lease)){
    EntityError(error,cap,"spawn position requires current pose, empty path, no claims or active enemy");goto failed;
 }
 if(!ActorFactoryPrepareCurrent(f)||!G_Cod1ActorSpawnPostinitSession(s,id,&q.spawner,&lease,&run,error,cap)||'''))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==11,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
