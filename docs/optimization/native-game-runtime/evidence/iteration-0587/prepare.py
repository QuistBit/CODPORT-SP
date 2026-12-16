from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0587')
prev=w.parent/'iteration-0586'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0586/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0588' and b['source']['after']['sha256']=='2c6054507e77783b4392f07a2da5553cc881bbdf52d33e972a137527a10c3bfc'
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
edit('src/game/g_cod1_path_sight.inc',
 ("    status=trap_Cod1PathSight(&q,&result);",
  "    status=trap_Cod1PathSight(&q,&result);\n    if(status!=COD1_SPATIAL_OK){\n        unsigned p[3],v[3],o[3],ang[3];\n        memcpy(p,q.start,sizeof(p));memcpy(v,q.end,sizeof(v));\n        memcpy(o,shared.currentOrigin,sizeof(o));memcpy(ang,shared.currentAngles,sizeof(ang));\n        G_Printf(\"[E0589 sight] slot=%u generation=%u model=%d type=%d contents=%x status=%d s=%08x,%08x,%08x e=%08x,%08x,%08x o=%08x,%08x,%08x a=%08x,%08x,%08x\\n\",\n            ref.slot,ref.generation,model,type,q.expectedContents,status,\n            p[0],p[1],p[2],v[0],v[1],v[2],o[0],o[1],o[2],ang[0],ang[1],ang[2]);\n    }"))
edit('src/game/g_cod1_node_graph_stage.inc',
 (" if(entity>=c->owners->count||!c->owners->rows[entity].active||!Cod1GraphAcquireCurrent(c->acquire))return -1;",
  " if(entity>=c->owners->count||!c->owners->rows[entity].active||!Cod1GraphAcquireCurrent(c->acquire)){\n  G_Printf(\"[E0589 edge] before slot=%u from=%u to=%u done=%u hits=%u\\n\",entity,from,to,c->traces,c->hits);return -1;\n }"),
 (" if(!Cod1GraphAcquireCurrent(c->acquire)||result<0)return -1;",
  " {int current=Cod1GraphAcquireCurrent(c->acquire);if(!current||result<0){\n  G_Printf(\"[E0589 edge] after slot=%u from=%u to=%u done=%u hits=%u result=%d current=%d\\n\",\n   entity,from,to,c->traces,c->hits,result,current);return -1;\n }}"),
 (" if(!Cod1GraphAcquireCurrent(a)||C1NS_InitialDisconnect(&state,active,owners->count,owners->time,Cod1GraphInitialTrace,&context,&result)!=C1DP_OK||!Cod1GraphAcquireCurrent(a))goto done;",
  " {int phase=0,rc=0;\n  if(!Cod1GraphAcquireCurrent(a))phase=1;\n  else if((rc=C1NS_InitialDisconnect(&state,active,owners->count,owners->time,Cod1GraphInitialTrace,&context,&result))!=C1DP_OK)phase=2;\n  else if(!Cod1GraphAcquireCurrent(a))phase=3;\n  if(phase){\n   G_Printf(\"[E0589 scan] phase=%d status=%d rows=%u nodes=%u links=%u done=%u hits=%u tick=%d\\n\",\n    phase,rc,owners->count,g->count,g->linkCount,context.traces,context.hits,owners->time);goto done;\n  }\n }"),
 (" if(!Cod1GraphLateOwnersCurrent(s,id,receipt)||!G_Cod1LateDisconnectBegin(&world))return 0;",
  " if(!Cod1GraphLateOwnersCurrent(s,id,receipt)){G_Printf(\"[E0589 graph] phase=1\\n\");return 0;}\n if(!G_Cod1LateDisconnectBegin(&world)){G_Printf(\"[E0589 graph] phase=2\\n\");return 0;}"),
 (" cod1GraphLatePin.built=ok;return ok;",
  " if(!ok)G_Printf(\"[E0589 graph] phase=3\\n\");\n cod1GraphLatePin.built=ok;return ok;"))
edit(h+'g_cod1_actor_postcohort.inc',
 ("!Cod1ActorPrefixAccounting(cod1ActorPrefix.epoch))return 0;",
  "!Cod1ActorPrefixAccounting(cod1ActorPrefix.epoch)){G_Printf(\"[E0589 group] phase=1 step=%d\\n\",step);return 0;}"),
 ("       r->entryStatus!=GSC_ENTITY_ENTRY_RETURNED)return 0;",
  "       r->entryStatus!=GSC_ENTITY_ENTRY_RETURNED){G_Printf(\"[E0589 group] phase=2 row=%u\\n\",i);return 0;}"))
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
