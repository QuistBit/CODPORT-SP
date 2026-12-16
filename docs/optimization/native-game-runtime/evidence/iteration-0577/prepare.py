from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0577')
prev=w.parent/'iteration-0576'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0576/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0578' and b['source']['after']['sha256']=='905dc74220c22d4674a0677073b2973e244c780e29645b34730ca1f257884a80'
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
assert aggregate(before)==b['source']['after'] and len(before)==1941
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
edit(v+'gsc_fixture.c',
 ("const void *active_scripted_start;",
  "const void *active_scripted_start,*active_scripted_prefix;"))
edit(v+'gsc_vm_r243_scripted_prefix.inc',
 ("} R243ScriptedPrefixLease;",
  " MapValidationInput data;\n} R243ScriptedPrefixLease;"),
 ("static int r243_scripted_prefix_invoke(",
  "/* Only a mixed Actor call in the real executing VM may lend its selected\n * resources. The host request has already been checked by the VM. Never\n * turn a stale pointer, an ordinal alone or a start/stop call into a view. */\nGscActorCatalogView R243MapPrefixBindings(const GscRuntime*r,const GscAnimationCatalog*def,\n GscMapExecutionCertificate map,const GscActorScriptedPrefixRequest*input,\n int(*current)(void*),void*ctx,const GscActorPresenceHost*presence,uint64_t serial){\n R243ScriptedPrefixLease*l;\n GscActorCatalogView none={0};\n GscAnimationLengthRequest args[2];\n if(!r||!ctx||ctx!=r->active_scripted_prefix||current!=r243_scripted_prefix_current||\n    !mixed_scripted_program(r->program)||!r->map_actor_animations_enabled||\n    r->actor_presence_busy||r->r243_source_step_active)return none;\n l=ctx;\n if(l->r!=r||l->checking||!serial||serial!=l->actor||!input||input!=l->input||\n    !r243_scripted_prefix_scope(l)||l->caller->context_retired||\n    l->caller->depth<=0||l->caller->depth>MAX_FRAMES||l->caller->depth!=l->data.depth||\n    l->caller->frames[l->data.depth-1].fn!=l->data.fn||l->caller->frames[l->data.depth-1].pc!=l->data.pc||\n    input->entity.epoch!=map.receipt||input->runtime_identity!=l->instance||\n    input->catalog_identity!=l->catalog||input->now_ms!=l->now)return none;\n args[0]=input->animation;args[1]=input->root;\n return R232MapBindings(&l->data,r,def,map,presence,serial,l->instance,l->catalog,args,input->root_present?2:1);\n}\nstatic int r243_scripted_prefix_invoke("),
 (" accepted=l.host.invoke(l.host.user,&q,&target,&admitted,why,sizeof(why),r243_scripted_prefix_current,&l);\n",
  " if(r->active_scripted_prefix||caller->depth<=0||caller->depth>MAX_FRAMES)goto callback_retired;\n l.data.program=gsc_runtime_program_identity(r);\n l.data.depth=caller->depth;l.data.fn=caller->frames[caller->depth-1].fn;l.data.pc=caller->frames[caller->depth-1].pc;\n r->active_scripted_prefix=&l;\n accepted=l.host.invoke(l.host.user,&q,&target,&admitted,why,sizeof(why),r243_scripted_prefix_current,&l);\n r->active_scripted_prefix=NULL;"))
edit(v+'gsc_session_map_scripted_pair.inc',
 ("static int session_map_prefix_invoke(",
  "/* A fresh prefix may use the map catalog only during its own borrowed\n * invocation. End the loan before returning the queue receipt to the VM. */\nstatic SessionMapScripted*session_active_prefix;\nstatic uintptr_t session_prefix_sequence;\nstatic int session_map_prefix_current(void*token){\n SessionMapScripted*l=session_active_prefix;\n if(!l||(uintptr_t)token!=session_prefix_sequence)return 0;\n if(session_map_scripted_current(l))return 1;\n l->base.cancelled=1;return 0;\n}\nextern GscActorCatalogView R243MapPrefixBindings(const GscRuntime*,const GscAnimationCatalog*,\n GscMapExecutionCertificate,const GscActorScriptedPrefixRequest*,int(*)(void*),void*,const GscActorPresenceHost*,uint64_t);\nGscActorCatalogView MapSessionPrefixView(GscSession*s,uint64_t id,uint64_t early,GscMapExecutionCertificate map,\n const GscActorScriptedPrefixHost*provider,const GscActorScriptedPrefixRequest*q,int(*current)(void*),\n void*token,int claim,const GscActorPresenceHost*presence,uint64_t serial){\n SessionMapScripted*l=session_active_prefix;\n GscActorCatalogView none={0},v;\n if(!l||!s||s!=l->base.s||id!=l->base.id||!provider||!provider->invoke||\n    provider->invoke!=l->prefix.invoke||provider->user!=l->prefix.user||\n    (uintptr_t)token!=session_prefix_sequence||current!=session_map_prefix_current||\n    q!=&l->physical||l->base.checking||(claim!=0&&claim!=1)||l->base.taken==claim||\n    !session_map_scripted_scope(l)||!MapSessionResources(s,early,map,l->base.map,presence))return none;\n v=R243MapPrefixBindings(l->base.r,s->animation_namespace_catalogs[0],map,l->input,\n      l->base.current,l->base.context,presence,serial);\n if(!v.program||v.instance!=l->base.instance||v.program!=s->actor_cache_program||\n    v.program!=s->script_roots_program||v.program!=gsc_program_identity(s->program))return none;\n if(claim)l->base.taken=1;\n return v;\n}\nstatic int session_map_prefix_invoke("),
 ("    ok=l.prefix.invoke(l.prefix.user,&l.physical,&receipt,&result,error,cap,session_map_scripted_current,&l);\n",
  "    if(session_active_prefix||session_prefix_sequence==UINTPTR_MAX)return 0;\n    ++session_prefix_sequence;session_active_prefix=&l;\n    ok=l.prefix.invoke(l.prefix.user,&l.physical,&receipt,&result,error,cap,session_map_prefix_current,(void*)session_prefix_sequence);\n    session_active_prefix=NULL;"))
edit('src/game/gsc_host/g_cod1_gsc_test.c',
 ("extern int MapSessionTagView(",
  "extern GscActorCatalogView MapSessionPrefixView(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,\n const GscActorScriptedPrefixHost*,const GscActorScriptedPrefixRequest*,int(*)(void*),void*,int,\n const GscActorPresenceHost*,uint64_t);\nGscActorCatalogView G_Cod1MapPrefixView(const cod1ActorBankOwner_t*b,const GscActorScriptedPrefixHost*provider,\n const GscActorScriptedPrefixRequest*q,int(*current)(void*),void*ctx,int claim,uint64_t serial){\n GscMapExecutionCertificate map={G_Cod1EntityMapEpoch(),GscCampaignProgramCurrent};\n GscActorCatalogView none={0},v;\n if(!q||!GscMapReceiverScope(b,map))return none;\n v=MapSessionPrefixView(gscTestSession,b->id,b->early,map,provider,q,current,ctx,claim,G_Cod1ActorPresenceHost(),serial);\n return v.program==b->program?v:none;\n}\nextern int MapSessionTagView("))
edit(h+'g_cod1_actor_scripted_prefix.inc',
 ("static int FreshPrefixInvoke(",
  "static int ActorMapPrefixCheck(FreshPrefixCall*,const GscActorScriptedPrefixRequest*,int(*)(void*),void*);\nstatic int FreshPrefixInvoke("),
 (" int admitted=0,ok=0;char why[256];(void)user;\n",
  " int admitted=0,ok=0,map=cod1GenericMapOwner.program!=0;char why[256];(void)user;"),
 ("if(!ActorGoalLease(&c->request.entity,&lease)||G_Cod1ActorGenericPresent(&lease.entity)!=1)goto done;",
  "if(!ActorGoalLease(&c->request.entity,&lease)||(!map&&G_Cod1ActorGenericPresent(&lease.entity)!=1))goto done;"),
 ("if(!FreshRequestCurrent(c)||!FreshTarget(c))goto done;",
  "if(!map&&(!FreshRequestCurrent(c)||!FreshTarget(c)))goto done;"),
 ("if(!MoodyPreviousRecord(c,&c->previousRecord,",
  "if(!map&&!MoodyPreviousRecord(c,&c->previousRecord,"),
 (" if(!FreshOwnerCurrent(c)||current(context)!=1||!FreshOwnerCurrent(c)||",
  " if(map){\n  if(!ActorMapPrefixCheck(c,input,current,context))goto done;\n }else if(!FreshOwnerCurrent(c)||current(context)!=1||!FreshOwnerCurrent(c)||"))
edit(h+'g_cod1_actor_placed_init.inc',
 before_line('/* Read-only receiver validation. No tree acquisition',inc('prefix.inc')),
 ("static int ActorMapReadOperands(const GscActorAnimationRequest*q,\n const GscActorLookRequest*lookNodes,const GscActorCatalogView*v,\n const c1XAnimTree_t*tree,uint64_t epoch,C1MapClipRead*before,int finish){\n const GscAnimationLengthRequest*args=q?q->animation:lookNodes?lookNodes->animation:NULL;\n unsigned i;\n if((q&&lookNodes)||(q&&(q->runtime_identity!=v->instance||q->catalog_identity!=v->space))||\n    (lookNodes&&(lookNodes->runtime_identity!=v->instance||lookNodes->catalog_identity!=v->space)))return 0;\n for(i=0;i<6;i++){\n  unsigned ordinal=args&&(!lookNodes||i<3)?args[i].ordinal:0;\n  C1MapClipRead item;\n  if(!ordinal){if(v->command[i].index||v->command[i].parentOrdinal)return 0;continue;}\n  if(args[i].runtime_identity!=v->instance||\n     ordinal>=tree->count||!v->command[i].index||v->command[i].index>=v->nodes||\n     v->command[i].parentOrdinal!=tree->defs[ordinal].parent||\n     cod1GenericNames[ordinal].ordinal!=ordinal||args[i].flags!=cod1GenericNames[ordinal].flags||\n     strcmp(args[i].name,cod1GenericNames[ordinal].name))return 0;\n  if(tree->defs[ordinal].children)continue;\n  memset(&item,0,sizeof(item));\n  if(!ActorMapClipRead(ordinal,epoch,&item))return 0;\n  if(finish){if(memcmp(&item,before+i,sizeof(item)))return 0;}\n  else memcpy(before+i,&item,sizeof(item));\n }\n return 1;\n}\n",
  "static int ActorMapReadList(const GscAnimationLengthRequest*args,unsigned count,\n const GscActorCatalogView*v,const c1XAnimTree_t*tree,uint64_t epoch,C1MapClipRead*before,int finish){\n unsigned i;\n if(count>6||(count&&(!args||!before)))return 0;\n for(i=0;i<6;i++){\n  unsigned ordinal=i<count?args[i].ordinal:0;\n  C1MapClipRead item;\n  if(!ordinal){if(v->command[i].index||v->command[i].parentOrdinal)return 0;continue;}\n  if(args[i].runtime_identity!=v->instance||\n     ordinal>=tree->count||!v->command[i].index||v->command[i].index>=v->nodes||\n     v->command[i].parentOrdinal!=tree->defs[ordinal].parent||\n     cod1GenericNames[ordinal].ordinal!=ordinal||args[i].flags!=cod1GenericNames[ordinal].flags||\n     strcmp(args[i].name,cod1GenericNames[ordinal].name))return 0;\n  if(tree->defs[ordinal].children)continue;\n  memset(&item,0,sizeof(item));\n  if(!ActorMapClipRead(ordinal,epoch,&item))return 0;\n  if(finish){if(memcmp(&item,before+i,sizeof(item)))return 0;}\n  else memcpy(before+i,&item,sizeof(item));\n }\n return 1;\n}\n\nstatic int ActorMapReadOperands(const GscActorAnimationRequest*q,\n const GscActorLookRequest*lookNodes,const GscActorCatalogView*v,\n const c1XAnimTree_t*tree,uint64_t epoch,C1MapClipRead*before,int finish){\n const GscAnimationLengthRequest*args=q?q->animation:lookNodes?lookNodes->animation:NULL;\n if((q&&lookNodes)||(q&&(q->runtime_identity!=v->instance||q->catalog_identity!=v->space))||\n    (lookNodes&&(lookNodes->runtime_identity!=v->instance||lookNodes->catalog_identity!=v->space)))return 0;\n return ActorMapReadList(args,q?6:lookNodes?3:0,v,tree,epoch,before,finish);\n}"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1941 and len(changes)==6,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
