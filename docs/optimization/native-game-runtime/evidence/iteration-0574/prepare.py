from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0574')
prev=w.parent/'iteration-0573'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0573/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0575' and b['source']['after']['sha256']=='6c4b1d2b5bc9923e8f5d001f5f30f7eec440ba2c9181f28ce0e9a50a96219b7b'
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
assert aggregate(before)==b['source']['after'] and len(before)==1940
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
edit(v+'gsc_vm_r232_actor_look.inc',
 ("GscEntityRef entity,argument;int has_argument;",
  "GscEntityRef entity,argument;int has_argument;uint64_t tagTopology,tagRevision;"),
 ("/* Only a real typed three-operand invocation can open this view. The\n * receiver and invoke scopes are distinct, and share the actor serial. */",
  "/* The actor command and model query use distinct views. Neither\n * receiver proof can substitute for the other. */"),
 ("GscActorCatalogView R232MapLookData(",
  "/* A model tag is an entity read, never an Actor presence or an ordinal.\n * The two borrowed scopes share one model lease at this instruction. */\nint R232MapTagOwner(const GscRuntime*r,GscMapExecutionCertificate map,\n const GscEntityRef*input,int(*current)(void*),void*ctx,const GscActorLookRequest*q,\n uint64_t program,uint64_t lease,uint64_t topology,uint64_t revision){\n MapValidationInput*m=mapValidationInput;\n R232ActorLookLease*l;\n const GscActorLookRequest*request;\n if(!m||m->lease||!r||!input||input!=m->borrowed||current!=map_look_nodes_current||\n    m->current!=current||!ctx||ctx!=m->context||q!=m->look||!(request=m->lookExpected)||\n    !actor_look_tag(request->method)||!lease||!topology||!revision)return 0;\n l=ctx;\n if(l->runtime!=r||!r->map_actor_look_enabled||!r->map_actor_animations_enabled||\n    r->r243_source_step_active||l->checking||!actor_look_scope(l)||l->task->context_retired||\n    m->depth<=0||m->depth>MAX_FRAMES||l->task->depth!=m->depth||\n    l->task->frames[m->depth-1].fn!=m->fn||l->task->frames[m->depth-1].pc!=m->pc||\n    !program||m->program!=program||gsc_runtime_program_identity(r)!=program||\n    r->animation_namespace_busy||r->animation_namespace.map_certificate.receipt!=map.receipt||\n    r->animation_namespace.map_certificate.current!=map.current||input->epoch!=map.receipt||\n    memcmp(input,&l->entity,sizeof(*input))||memcmp(input,&request->entity,sizeof(*input))||\n    request->runtime_identity!=l->instance||request->catalog_identity!=l->catalog||\n    request->now_ms!=l->now||(q&&(input!=&q->entity||memcmp(q,request,sizeof(*q)))))return 0;\n if(!m->serial){\n  if(q)return 0;\n  m->serial=lease;l->tagTopology=topology;l->tagRevision=revision;\n }\n return m->serial==lease&&l->tagTopology==topology&&l->tagRevision==revision;\n}\nGscActorCatalogView R232MapLookData("),
 ("if(q&&(!m->lookExpected||!m->serial",
  "if(!q&&m->lookExpected)return none;\n if(q&&(!m->lookExpected||!m->serial"),
 ("MapValidationInput m={0};int mapNodes;",
  "MapValidationInput m={0};int mapNodes,mapTag;"),
 ("    error[0]=0;\n    if(mapNodes){\n        Task*t=l.task;",
  "    mapTag=r->map_actor_look_enabled&&actor_look_tag(kind);\n    error[0]=0;\n    if(mapNodes||mapTag){\n        Task*t=l.task;\n        if(mapTag)m.lookExpected=&original;"),
 ("    if(mapNodes){\n        if(mapValidationInput||!m.serial)",
  "    if(mapNodes||mapTag){\n        if(mapValidationInput||!m.serial)"))
edit(v+'gsc_session_map_actor_look.inc',
 ("static int session_map_actor_look_validate(",
  "extern int R232MapTagOwner(const GscRuntime*,GscMapExecutionCertificate,const GscEntityRef*,\n int(*)(void*),void*,const GscActorLookRequest*,uint64_t,uint64_t,uint64_t,uint64_t);\nint MapSessionTagView(GscSession*s,uint64_t id,uint64_t early,uint64_t program,\n GscMapExecutionCertificate map,const GscActorPresenceHost*presence,const GscEntityRef*input,\n uint64_t instance,int now,int(*current)(void*),void*ctx,const GscActorLookRequest*q,\n int finish,uint64_t lease,uint64_t topology,uint64_t revision){\n SessionMapActorLookLease*l=sessionMapLookValidation;\n if(!l||!s||l->s!=s||l->id!=id||l->checking||l->committed||\n    l->nonce!=(uintptr_t)ctx||current!=session_map_look_nodes_current||\n    input!=(l->borrowed?&l->q.entity:&l->forwardedOwner)||q!=(l->borrowed?&l->q:NULL)||\n    (finish!=0&&finish!=1)||l->taken!=(finish?1:q?-1:0)||instance!=l->instance||now!=l->hostNow||\n    !session_map_actor_look_scope(l)||!MapSessionResources(s,early,map,l->map,presence)||\n    !program||program!=s->actor_cache_program||program!=s->script_roots_program||\n    program!=gsc_program_identity(s->program)||\n    !R232MapTagOwner(l->r,map,l->input,l->current,l->context,l->borrowed,\n        program,lease,topology,revision))return 0;\n l->taken=finish+1;\n if(q&&finish)l->committed=1;\n return 1;\n}\nstatic int session_map_actor_look_validate("),
 ("if(l.q.method==GSC_ACTOR_LOOK_NODES){",
  "if(l.q.method==GSC_ACTOR_LOOK_NODES||l.q.method==GSC_ACTOR_LOOK_TAG_ORIGIN||l.q.method==GSC_ACTOR_LOOK_TAG_ANGLES){"))
edit('src/game/gsc_host/g_cod1_gsc_test.c',
 ("/* This decision only selects providers in an existing declaration session.",
  "extern int MapSessionTagView(GscSession*,uint64_t,uint64_t,uint64_t,GscMapExecutionCertificate,\n const GscActorPresenceHost*,const GscEntityRef*,uint64_t,int,int(*)(void*),void*,\n const GscActorLookRequest*,int,uint64_t,uint64_t,uint64_t);\nint G_Cod1MapTagView(const cod1ActorBankOwner_t*b,const GscEntityRef*r,\n uint64_t runtime,int now,int(*current)(void*),void*ctx,const GscActorLookRequest*q,\n int finish,uint64_t lease,uint64_t topology,uint64_t revision){\n GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};\n return r&&GscMapReceiverScope(b,map)&&MapSessionTagView(gscTestSession,b->id,b->early,b->program,\n  map,G_Cod1ActorPresenceHost(),r,runtime,now,current,ctx,q,finish,lease,topology,revision);\n}\n/* This decision only selects providers in an existing declaration session."))
edit(h+'g_cod1_actor_look_host.inc',
 ("static int ActorLookPrivate(",
  "/* The one GAME tag sample is shared between origin and angles. A new\n * allocation or resource must never observe its predecessor's sample. */\ntypedef struct {\n    cod1ActorBankOwner_t bank;\n    GscEntityRef owner;\n    GscTreeModel model;\n    int tick;\n    unsigned index;\n    char tag[sizeof(((GscActorLookRequest*)0)->tag)];\n    float world[16];\n} C1ScriptTagCache;\nstatic C1ScriptTagCache scriptTagCache;\nstatic int ActorLookPrivate("),
 ("return ActorOverlap(p,n,cod1ActorLookOperation.readStage",
  "return ActorOverlap(p,n,&scriptTagCache,sizeof(scriptTagCache))||ActorOverlap(p,n,cod1ActorLookOperation.readStage"),
 ("static void ActorLookReset(void){ActorSightCancel();",
  "static void ActorLookReset(void){ActorSightCancel();memset(&scriptTagCache,0,sizeof(scriptTagCache));"),
 ("static int ActorLookValidate(",
  "#include \"g_cod1_script_model_tags.inc\"\nstatic int ActorLookValidate("),
 ("  return current&&now==level.time&&cod1GenericMapOwner.program",
  "  if(input->slot<MAX_GENTITIES&&scriptModelThreads[input->slot].born&&!ActorLookPrivate(input,sizeof(*input)))\n   return ScriptTagReadMap(input,runtime,now,NULL,NULL,error,cap,current,ctx);\n  return current&&now==level.time&&cod1GenericMapOwner.program"),
 ("  if(q.method!=GSC_ACTOR_LOOK_NODES||q.now_ms!=level.time||!cod1GenericMapOwner.program",
  "  if(q.method==GSC_ACTOR_LOOK_TAG_ORIGIN||q.method==GSC_ACTOR_LOOK_TAG_ANGLES)\n   return ScriptTagReadMap(&input->entity,q.runtime_identity,q.now_ms,input,out,error,cap,current,ctx);\n  if(q.method!=GSC_ACTOR_LOOK_NODES||q.now_ms!=level.time||!cod1GenericMapOwner.program"))
name=h+'g_cod1_script_model_tags.inc'
assert name not in before
put(root/name,inc('tags.inc').encode())
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1941 and len(changes)==5,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
