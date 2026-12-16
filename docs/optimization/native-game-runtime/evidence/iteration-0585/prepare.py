from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0585')
prev=w.parent/'iteration-0584'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0584/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0586' and b['source']['after']['sha256']=='188bf862360ce9c080b9281fbebe705fbdf16dffcdcda3b1453c23b380f555de'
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
assert aggregate(before)==b['source']['after'] and len(before)==1942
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
 ("static int session_start_with_fields(",
  "/* This bridge starts only after the composed prelude has returned and\n * before configured_main is attempted. It owns neither a placed INIT\n * continuation nor a VM task. A pin cannot cross a Session or a restart. */\ntypedef struct {\n    const SessionComposedStart *start;\n    GscSession *session;\n    GscRuntime *runtime;\n    GscProgram *program;\n    uint64_t id,receipt;\n    void (*retire)(uint64_t);\n    int step,checking,cancelled;\n} SessionComposedOwners;\nstatic SessionComposedOwners *session_composed_owners_active;\nstatic int session_composed_owners_pure(const SessionComposedOwners *c){\n    const GscSession *s=c?c->session:NULL;\n    return s&&c==session_composed_owners_active&&!session_cohort_active&&!c->cancelled&&\n        c->start&&s==c->start->root.s&&c->start->root.id==c->id&&session_composed_header(c->start)&&\n        !s->actor_construct_running&&!s->actor_graph_query&&s->runtime==c->runtime&&s->program==c->program&&\n        s->node_scripts_enabled&&s->node_script_phase==3&&s->node_graph_id==c->id&&\n        c->receipt&&s->node_graph_receipt==c->receipt&&s->node_graph_pin==c->receipt&&\n        s->node_graph_pin_id==c->id&&s->node_graph_retire==c->retire&&c->retire&&\n        !gsc_active_threads(c->runtime)&&!gsc_runtime_error(c->runtime)[0];\n}\nstatic int session_composed_owners_current(GscSession*s,uint64_t id,uint64_t receipt){\n    SessionComposedOwners *c=session_composed_owners_active;\n    int ok;\n    if(!c||s!=c->session||id!=c->id||receipt!=c->receipt||c->step==3||\n       !session_composed_owners_pure(c))return 0;\n    if(c->checking){c->cancelled=1;return 0;}\n    c->checking=1;\n    ok=session_actor_map_current(s)&&session_composed_owners_pure(c)&&\n       session_actor_program_current(s)&&session_composed_owners_pure(c)&&\n       session_node_scripts_current(s)&&session_composed_owners_pure(c);\n    c->checking=0;\n    if(!ok)c->cancelled=1;\n    return ok;\n}\nstatic int session_composed_owners_scope(GscSession*s,uint64_t id,uint64_t receipt,\n    const void*grant,int step){\n    SessionComposedOwners *c=session_composed_owners_active;\n    if(!c||grant!=c||s!=c->session||id!=c->id||receipt!=c->receipt||step!=c->step)return 0;\n    /* Cleanup also runs after an invalidation. It never grants publication\n     * on its own. The matching graph pin consumes the decision below. */\n    return step==3||((step==1||step==2)&&!c->checking&&session_composed_owners_pure(c));\n}\nstatic int session_composed_initial_owners(SessionComposedStart *pin){\n    GscSession *s=pin->root.s;\n    SessionComposedOwners c={0};\n    int ok=0,ended=0;\n    /* A Session with no graph services or resource has no owner pass. */\n    if(!s->node_graph_receipt&&!s->node_graph_id&&!s->node_graph_retire&&\n       !s->node_scripts_enabled&&!s->node_graph_pin&&!s->node_graph_pin_id&&\n       !s->connectpaths&&!s->disconnectpaths)return 1;\n    if(session_composed_owners_active||session_cohort_active||!session_composed_header(pin)||\n       !s->node_graph_receipt||s->node_graph_id!=pin->root.id||!s->node_graph_retire||\n       !s->node_scripts_enabled||s->node_script_phase!=3||s->node_graph_pin||s->node_graph_pin_id||\n       s->actor_graph_query||!s->connectpaths||!s->disconnectpaths)return 0;\n    c.session=s;c.start=pin;c.id=pin->root.id;c.runtime=s->runtime;c.program=s->program;\n    c.receipt=s->node_graph_receipt;c.retire=s->node_graph_retire;\n    session_composed_owners_active=&c;\n    s->node_graph_pin=c.receipt;s->node_graph_pin_id=c.id;\n#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n    ok=session_composed_owners_current(s,c.id,c.receipt)&&\n       session_composed_start_current(pin)&&session_composed_owners_pure(&c);\n    if(ok){\n        c.step=1;\n        ok=G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&pin->group,\n            s->actor_construct_count,1,0)==1;\n        c.step=0;\n        ok=ok&&session_composed_owners_pure(&c)&&session_composed_start_current(pin)&&\n           session_composed_owners_current(s,c.id,c.receipt);\n        if(ok){\n            c.step=2;\n            ok=G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&pin->group,\n                s->actor_construct_count,2,0)==1&&session_composed_owners_pure(&c);\n        }\n        c.step=3;\n        ended=G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&pin->group,\n            s->actor_construct_count,3,ok)==1;\n    }\n#endif\n    ok=ok&&ended&&session_composed_owners_pure(&c);\n    if(s->node_graph_pin==c.receipt&&s->node_graph_pin_id==c.id)\n        s->node_graph_pin=s->node_graph_pin_id=0;\n    else ok=0;\n    session_composed_owners_active=NULL;\n    return ok;\n}\nstatic int session_start_with_fields("),
 ("            ok=gsc_start_composed_map_after_bootstrap(",
  "            if(!session_composed_initial_owners(&pin)){\n                s->shellshock_initial_window=0;\n                return session_failed(s,\"composed map dynamic owner pass refused\",err,cap);\n            }\n            ok=gsc_start_composed_map_after_bootstrap("))
edit(v+'gsc_postcohort_private.h',
 ("#endif",
  "int G_Cod1ComposedOwnerStep(struct GscSession*,uint64_t,uint64_t,const void*,const GscMapExecutionCertificate*,uint32_t,int,int);\n#endif"))
edit(v+'gsc_session_postcohort.inc',
 (" SessionActorBootstrapLease*l=session_cohort_active;GscRuntime*r;GscProgram*p;int ok;\n",
  " SessionActorBootstrapLease*l=session_cohort_active;GscRuntime*r;GscProgram*p;int ok;\n\n if(session_composed_owners_active)return session_composed_owners_current(s,id,receipt);"),
 ("int gsc_session_postcohort_native_scope(GscSession*s,uint64_t id,uint64_t receipt,const void*a,int step){\n SessionActorBootstrapLease*l=session_cohort_active;\n",
  "int gsc_session_postcohort_native_scope(GscSession*s,uint64_t id,uint64_t receipt,const void*a,int step){\n SessionActorBootstrapLease*l=session_cohort_active;\n\n if(session_composed_owners_active)return session_composed_owners_scope(s,id,receipt,a,step);"))
edit(h+'g_cod1_actor_postcohort.inc',
 ("static int Cod1ActorPostCohortRowsCurrent(void){",
  "/* The composed prelude has already returned all placed entries. It does\n * not have the retained Training INIT plan. Require its own complete\n * accounting and the real prefix certificate before sharing the late pass. */\nint G_Cod1ComposedOwnerStep(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,\n const GscMapExecutionCertificate*group,uint32_t rows,int step,int keep){\n uint32_t i;\n if(!gsc_session_postcohort_native_scope(s,id,receipt,grant,step))return 0;\n if(step==3)return G_Cod1NodeGraphPostCohortEnd(s,id,receipt,grant,keep);\n if((step!=1&&step!=2)||!group||group->current!=Cod1ActorPrefixCurrent||\n    group->receipt!=cod1ActorPrefix.receipt||!rows||cod1ActorPrefix.placedRows!=rows||\n    cod1ActorPrefixBusy||cod1ActorLate.armed||!cod1ActorPrefix.runComplete||\n    !cod1AiDomain.complete||cod1AiDomain.invalid||cod1ActorPrefix.returnedRows!=rows||\n    !Cod1ActorPrefixAccounting(cod1ActorPrefix.epoch))return 0;\n for(i=0;i<rows;i++){\n    const cod1ActorBootstrapRow_t*r=&cod1ActorPrefix.rows[i];\n    if(!r->accounted||r->retired||r->stage!=COD1_ACTOR_ENTRY_ENTERED||\n       r->entryStatus!=GSC_ENTITY_ENTRY_RETURNED)return 0;\n }\n return step==1?G_Cod1NodeGraphPostCohortInitialOwners(s,id,receipt,grant):\n                G_Cod1NodeGraphPostCohortCurrent(s,id,receipt,grant);\n}\nstatic int Cod1ActorPostCohortRowsCurrent(void){"))
edit('src/game/g_cod1_late_disconnect_world.inc',
 ("/* Fixed original6FAD0 zero-transition input, NOT a spatial world receipt.\n * It reads native active/path bits only. Every live slot is represented;\n * unknown owners (outside their verified phase) refuse.\n * 1000 alone and2000 alone do not reach native726C0. Both remain unsupported\n * here until that candidate/trace contract is separately implemented. */",
  "/* Original 6FAD0 after the placement world has retired. Every live slot\n * needs a current allocation and a known role. Pin the full spatial state\n * of each typed dynamic brush for the target-only 726C0 queries. This is\n * not an authorization for a general trace over the rest of the world. */"),
 ("int inuse,reserve,helper,turret,spawner,isActor;",
  "entityShared_t shared;int model,inuse,reserve,helper,turret,spawner,isActor;"),
 (" if(!Cod1PathNodeOwnerFlags(&typed,&value.owner.flags)||\n    (value.owner.flags&~0x3000u)||(value.owner.flags&0x3000u)==0x3000u)return 0;",
  " if(!Cod1PathNodeOwnerFlags(&typed,&value.owner.flags)||(value.owner.flags&~0x3000u))return 0;\n if(value.owner.flags==0x3000u){\n  const gentity_t*e=g_entities+slot;\n  if(value.isActor||value.turret||value.spawner||\n     !Cod1PlacementDynamic(&ref,&cod1PathEntities[slot],e,value.owner.flags,0))return 0;\n  value.shared=e->r;value.model=e->s.modelindex;\n }"),
 ("int G_Cod1LateDisconnectCurrent(uint64_t receipt){",
  "static int Cod1LateDisconnectFresh(void){\n return G_Cod1EntityMapEpoch()&&g_cod1MapEntities&&!level.spawning&&!level.restarted&&\n  !cod1PathWorldPhase&&!cod1PlacementReceipt&&!cod1NodeWorldReceipt;\n}\nint G_Cod1LateDisconnectCurrent(uint64_t receipt){"),
 ("if(!G_Cod1EntityMapEpoch()||!g_cod1MapEntities||cod1PathWorldPhase||",
  "if(!Cod1LateDisconnectFresh()||"),
 ("ok=!cod1LateDisconnectWorld.cancelled&&g_cod1MapEntities&&!cod1PathWorldPhase&&",
  "ok=!cod1LateDisconnectWorld.cancelled&&Cod1LateDisconnectFresh()&&"),
 ("    !G_Cod1EntityMapEpoch()||!g_cod1MapEntities||cod1PathWorldPhase||",
  "    !Cod1LateDisconnectFresh()||"))
edit('src/game/g_cod1_path_entity_host.h',
 ("/* Original6FAD0 active/flags snapshot only, zero candidate transitions.\n * No spatial/contents grant. Unknown player or both3000 refuses. */",
  "/* Original 6FAD0 active/flags snapshot. Only current typed dynamic\n * brushes may own a target-only trace. No general spatial grant. */"))
edit('src/game/g_cod1_node_graph_stage.inc',
 ("const cod1PathNodeOwners_t*owners;} C1GraphInitial;",
  "const cod1PathNodeOwners_t*owners;unsigned traces,hits;} C1GraphInitial;"),
 (" if(cod1GraphLatePin.active)return -1; /* Fixed late cohort has no candidate transitions. */\n",
  ""),
 (" return Cod1GraphAcquireCurrent(c->acquire)?result:-1;",
  " if(!Cod1GraphAcquireCurrent(c->acquire)||result<0)return -1;\n c->traces++;c->hits+=(unsigned)result;\n return result;"),
 (" * A proved no3000 late scope selects no disconnect targets; execute the real body,\n * preserving its guards and callback, rather than issuing a ready shortcut.\n * General placement/trace world, main scheduling and dynamic3000 remain separate. */",
  " * The fresh late pin permits the same target-only callback after the\n * temporary placement world has retired. A failed scan discards the graph. */"),
 (" context.acquire=a;context.owners=owners;",
  " memset(&context,0,sizeof(context));\n context.acquire=a;context.owners=owners;"),
 (" for(i=0;i<owners->count;i++)if(active[i])cod1PathOwnerRefs[i]=owners->rows[i].ref;",
  " if(cod1GraphLatePin.active&&result.completed){\n  G_Printf(\"[Campaign] late owners=%u dynamic=%u links=%u traces=%u blocked=%u tick=%d\\n\",\n   owners->count,result.completed,g->linkCount,context.traces,context.hits,owners->time);\n  if(!Cod1GraphAcquireCurrent(a))goto done;\n }\n for(i=0;i<owners->count;i++)if(active[i])cod1PathOwnerRefs[i]=owners->rows[i].ref;"))
revision_headers=json.loads(prior(581,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
