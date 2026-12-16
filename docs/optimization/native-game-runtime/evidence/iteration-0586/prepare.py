from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0586')
prev=w.parent/'iteration-0585'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0585/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0587' and b['source']['after']['sha256']=='250808ed8161a9b48b97f4ef4b6dcba979f1fed43f7175b62c1d616537f1970e'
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
edit(h+'g_cod1_actor_postcohort.inc',
 ("/* The composed prelude has already returned all placed entries. It does\n * not have the retained Training INIT plan. Require its own complete\n * accounting and the real prefix certificate before sharing the late pass. */\nint G_Cod1ComposedOwnerStep(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,\n const GscMapExecutionCertificate*group,uint32_t rows,int step,int keep){\n uint32_t i;\n if(!gsc_session_postcohort_native_scope(s,id,receipt,grant,step))return 0;\n if(step==3)return G_Cod1NodeGraphPostCohortEnd(s,id,receipt,grant,keep);\n if((step!=1&&step!=2)||!group||group->current!=Cod1ActorPrefixCurrent||\n    group->receipt!=cod1ActorPrefix.receipt||!rows||cod1ActorPrefix.placedRows!=rows||\n    cod1ActorPrefixBusy||cod1ActorLate.armed||!cod1ActorPrefix.runComplete||\n    !cod1AiDomain.complete||cod1AiDomain.invalid||cod1ActorPrefix.returnedRows!=rows||\n    !Cod1ActorPrefixAccounting(cod1ActorPrefix.epoch))return 0;\n for(i=0;i<rows;i++){\n    const cod1ActorBootstrapRow_t*r=&cod1ActorPrefix.rows[i];\n    if(!r->accounted||r->retired||r->stage!=COD1_ACTOR_ENTRY_ENTERED||\n       r->entryStatus!=GSC_ENTITY_ENTRY_RETURNED)return 0;\n }\n return step==1?G_Cod1NodeGraphPostCohortInitialOwners(s,id,receipt,grant):\n                G_Cod1NodeGraphPostCohortCurrent(s,id,receipt,grant);\n}",
  "/* Only an already adopted BSP set can reach the composed late pass.\n * The Session copy may have different field adapters. Match construction,\n * entry, map validator and placed order to the selected native host. */\nstatic int Cod1ActorBspCohortCurrent(uint64_t);\nstatic int Cod1ActorPrefixAdoptBsp(void*,const GscActorBootstrapServices*,char*,size_t);\nstatic int Cod1ActorPrefixRun(void*,const GscActorBootstrapServices*,char*,size_t);\nstatic int Cod1ComposedOwnerIdentity(const GscSessionActorBootstrapHost*adopted,uint32_t rows){\n const GscSessionActorBootstrapHost*selected=&cod1ActorPrefixHost;\n uint32_t i;\n if(!adopted||!rows||rows>GSC_AI_ARRAY_CAPACITY||rows>COD1_ACTOR_CAPACITY||\n    !cod1ActorPrefix.selected||!cod1ActorPrefix.constructionComplete||\n    !cod1ActorPrefix.receipt||cod1ActorPrefix.placedRows!=rows||\n    selected->placed_count!=rows||adopted->placed_count!=rows||\n    selected->placed_cohort||adopted->placed_cohort||\n    selected->construct!=Cod1ActorPrefixAdoptBsp||adopted->construct!=selected->construct||\n    selected->run!=Cod1ActorPrefixRun||adopted->run!=selected->run||\n    selected->map_certificate.current!=Cod1ActorBspCohortCurrent||\n    selected->map_certificate.receipt!=cod1ActorPrefix.receipt||\n    adopted->map_certificate.current!=selected->map_certificate.current||\n    adopted->map_certificate.receipt!=selected->map_certificate.receipt)return 0;\n for(i=0;i<rows;i++){\n    const GscEntityRef*current=&cod1ActorPrefix.rows[i].entity;\n    if(!Cod1AiRefEqual(current,&adopted->placed[i])||\n       !Cod1AiRefEqual(current,&selected->placed[i]))return 0;\n }\n return 1;\n}\n/* The composed prelude has already returned all placed entries. It does\n * not have the retained Training INIT plan. Require its own complete\n * accounting and the real prefix certificate before sharing the late pass. */\nint G_Cod1ComposedOwnerStep(GscSession*s,uint64_t id,uint64_t receipt,const void*grant,\n const GscSessionActorBootstrapHost*adopted,uint32_t rows,int step,int keep){\n uint32_t i;\n if(!gsc_session_postcohort_native_scope(s,id,receipt,grant,step))return 0;\n if(step==3)return G_Cod1NodeGraphPostCohortEnd(s,id,receipt,grant,keep);\n if((step!=1&&step!=2)||!Cod1ComposedOwnerIdentity(adopted,rows)||\n    cod1ActorPrefixBusy||cod1ActorLate.armed||!cod1ActorPrefix.runComplete||\n    !cod1AiDomain.complete||cod1AiDomain.invalid||cod1ActorPrefix.returnedRows!=rows||\n    !Cod1ActorBspCohortCurrent(cod1ActorPrefix.receipt)||!Cod1ActorPrefixAccounting(cod1ActorPrefix.epoch))return 0;\n for(i=0;i<rows;i++){\n    const cod1ActorBootstrapRow_t*r=&cod1ActorPrefix.rows[i];\n    if(!r->accounted||r->retired||r->stage!=COD1_ACTOR_ENTRY_ENTERED||\n       r->entryStatus!=GSC_ENTITY_ENTRY_RETURNED)return 0;\n }\n return step==1?G_Cod1NodeGraphPostCohortInitialOwners(s,id,receipt,grant):\n                G_Cod1NodeGraphPostCohortCurrent(s,id,receipt,grant);\n}"))
edit(v+'gsc_postcohort_private.h',
 ("int G_Cod1ComposedOwnerStep(struct GscSession*,uint64_t,uint64_t,const void*,const GscMapExecutionCertificate*,uint32_t,int,int);",
  "struct GscSessionActorBootstrapHost;\nint G_Cod1ComposedOwnerStep(struct GscSession*,uint64_t,uint64_t,const void*,const struct GscSessionActorBootstrapHost*,uint32_t,int,int);"))
edit(v+'gsc_session.c',
 ("static int session_composed_initial_owners(SessionComposedStart *pin){\n    GscSession *s=pin->root.s;\n    SessionComposedOwners c={0};\n    int ok=0,ended=0;\n    /* A Session with no graph services or resource has no owner pass. */\n    if(!s->node_graph_receipt&&!s->node_graph_id&&!s->node_graph_retire&&\n       !s->node_scripts_enabled&&!s->node_graph_pin&&!s->node_graph_pin_id&&\n       !s->connectpaths&&!s->disconnectpaths)return 1;\n    if(session_composed_owners_active||session_cohort_active||!session_composed_header(pin)||\n       !s->node_graph_receipt||s->node_graph_id!=pin->root.id||!s->node_graph_retire||\n       !s->node_scripts_enabled||s->node_script_phase!=3||s->node_graph_pin||s->node_graph_pin_id||\n       s->actor_graph_query||!s->connectpaths||!s->disconnectpaths)return 0;\n    c.session=s;c.start=pin;c.id=pin->root.id;c.runtime=s->runtime;c.program=s->program;\n    c.receipt=s->node_graph_receipt;c.retire=s->node_graph_retire;\n    session_composed_owners_active=&c;\n    s->node_graph_pin=c.receipt;s->node_graph_pin_id=c.id;\n#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n    ok=session_composed_owners_current(s,c.id,c.receipt)&&\n       session_composed_start_current(pin)&&session_composed_owners_pure(&c);\n    if(ok){\n        c.step=1;\n        ok=G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&pin->group,\n            s->actor_construct_count,1,0)==1;\n        c.step=0;\n        ok=ok&&session_composed_owners_pure(&c)&&session_composed_start_current(pin)&&\n           session_composed_owners_current(s,c.id,c.receipt);\n        if(ok){\n            c.step=2;\n            ok=G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&pin->group,\n                s->actor_construct_count,2,0)==1&&session_composed_owners_pure(&c);\n        }\n        c.step=3;\n        ended=G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&pin->group,\n            s->actor_construct_count,3,ok)==1;\n    }\n#endif\n    ok=ok&&ended&&session_composed_owners_pure(&c);\n    if(s->node_graph_pin==c.receipt&&s->node_graph_pin_id==c.id)\n        s->node_graph_pin=s->node_graph_pin_id=0;\n    else ok=0;\n    session_composed_owners_active=NULL;\n    return ok;\n}",
  "static const char*session_composed_initial_owners(SessionComposedStart *pin){\n    GscSession *s=pin->root.s;\n    SessionComposedOwners c={0};\n    const char *why=\"composed map owner pass requires a current map and program\";\n    int ok=0,ended=0;\n    /* A Session with no graph services or resource has no owner pass. */\n    if(!s->node_graph_receipt&&!s->node_graph_id&&!s->node_graph_retire&&\n       !s->node_scripts_enabled&&!s->node_graph_pin&&!s->node_graph_pin_id&&\n       !s->connectpaths&&!s->disconnectpaths)return NULL;\n    if(session_composed_owners_active||session_cohort_active||!session_composed_header(pin)||\n       !s->node_graph_receipt||s->node_graph_id!=pin->root.id||!s->node_graph_retire||\n       !s->node_scripts_enabled||s->node_script_phase!=3||s->node_graph_pin||s->node_graph_pin_id||\n       s->actor_graph_query||!s->connectpaths||!s->disconnectpaths)\n        return \"composed map owner pass requires the published graph and both methods\";\n    c.session=s;c.start=pin;c.id=pin->root.id;c.runtime=s->runtime;c.program=s->program;\n    c.receipt=s->node_graph_receipt;c.retire=s->node_graph_retire;\n    session_composed_owners_active=&c;\n    s->node_graph_pin=c.receipt;s->node_graph_pin_id=c.id;\n#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n    ok=session_composed_owners_current(s,c.id,c.receipt)&&\n       session_composed_start_current(pin)&&session_composed_owners_pure(&c);\n    if(ok){\n        c.step=1;\n        why=\"composed map native owner scan refused\";\n        ok=G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&s->actor_bootstrap,\n            s->actor_construct_count,1,0)==1;\n        c.step=0;\n        if(ok){\n            why=\"composed map owner changed after initial scan\";\n            ok=session_composed_owners_pure(&c)&&session_composed_start_current(pin)&&\n               session_composed_owners_current(s,c.id,c.receipt);\n        }\n        if(ok){\n            c.step=2;\n            why=\"composed map native owner revalidation refused\";\n            ok=G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&s->actor_bootstrap,\n                s->actor_construct_count,2,0)==1&&session_composed_owners_pure(&c);\n        }\n        c.step=3;\n        if(ok)why=\"composed map native owner commit refused\";\n        ended=G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&s->actor_bootstrap,\n            s->actor_construct_count,3,ok)==1;\n    }\n#endif\n    ok=ok&&ended&&session_composed_owners_pure(&c);\n    if(s->node_graph_pin==c.receipt&&s->node_graph_pin_id==c.id)\n        s->node_graph_pin=s->node_graph_pin_id=0;\n    else ok=0;\n    session_composed_owners_active=NULL;\n    return ok?NULL:why;\n}"),
 ("            if(!session_composed_initial_owners(&pin)){\n                s->shellshock_initial_window=0;\n                return session_failed(s,\"composed map dynamic owner pass refused\",err,cap);\n            }",
  "            const char *refusal=session_composed_initial_owners(&pin);\n            if(refusal){\n                s->shellshock_initial_window=0;\n                return session_failed(s,refusal,err,cap);\n            }"))
revision_headers=json.loads(prior(581,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==3,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
