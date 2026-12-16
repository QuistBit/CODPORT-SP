from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0601')
prev=w.parent/'iteration-0600'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0600/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0602' and b['source']['after']['sha256']=='dbfc6a322252aad0cf6a4fe6d801f156d78eaca68d69e202143d9c2873d1a742'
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

entry=json.loads(prior(600,'ENTRY.json'))
assert entry['source_set']==b['source']['after'] and entry['failed']['script_line']==24
assert entry['failed']['helper']=='PutGunInHand' and entry['starts'][0][1]==1150
assert entry['experiment']=='E0602'
edit(h+'g_cod1_campaign_features47.h',
     ('X(PLACED_INIT,g_cod1GscPlacedInit,1,0,0)','X(PLACED_INIT,g_cod1GscPlacedInit,1,0,1)'),
     ('X(PLACED_STATE,g_cod1GscPlacedCurrentState,1,0,0)','X(PLACED_STATE,g_cod1GscPlacedCurrentState,1,0,1)'),
     ('X(PLACED_COHORT,g_cod1GscPlacedCohort,1,0,0)','X(PLACED_COHORT,g_cod1GscPlacedCohort,1,0,1)'))
p=h+'g_cod1_gsc_test.c'
t=read(base/p)
start=t.index('int G_Cod1GscTestPreparePlacedResources(void){')
end=t.index('#include "g_cod1_native_thread_frame.inc"',start)
edit(p,(t[start:end],inc('resources.inc')))
edit(v+'gsc_session.c',before_line('static int session_start_with_fields(GscSession',inc('cohort.inc')),
    ('!s->actor_bootstrap_enabled||s->actor_bootstrap.placed_cohort||!s->actor_construct_complete||',
     '!session_bsp_actors_can_import(s)||'))
edit(h+'g_cod1_actor_bootstrap_host.inc',
    ('if(!accepted){ok=0;Cod1ActorPrefixFail(error,size,"placed original INIT initial invocation refused");goto done;}',
     '''if(!accepted){
          ok=0;
          if(!error||!size||!error[0])Cod1ActorPrefixFail(error,size,"placed original INIT initial invocation refused");
          else if(!cod1ActorPrefix.error[0])Cod1AiError(cod1ActorPrefix.error,sizeof(cod1ActorPrefix.error),error);
          goto done;
         }'''))
revision_headers=json.loads(prior(589,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
