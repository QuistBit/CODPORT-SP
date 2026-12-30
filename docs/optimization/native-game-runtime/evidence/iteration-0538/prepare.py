from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0538')
prev=w.parent/'iteration-0537'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0537/BUILD_INPUTS.json').read_bytes())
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
assert b['source']['after']['sha256']=='b089db1534193531e342beb47052025875677632727fa6702b0a5d8d826e14b8'
# Failure-only probe. The labels refer to lines in the uninstrumented E0539 sources.
names=['g_cod1_path_entity_registry.inc','g_cod1_node_prepare.inc','g_cod1_node_graph_stage.inc','gsc_host/g_cod1_gsc_test.c']
def diagnostic(name):
    rel='src/game/'+name
    data=(base/rel).read_bytes()
    lines=read(base/rel).splitlines(keepends=True)
    def change(n,old,new):
        lines[n-1]=sub(lines[n-1],old,new)
    def note(n,phase,slot=-1,row=-1,key='return 0;'):
        marker=f'C1D540Mark("{phase}",{n},{slot},{row})'
        repl=f'return {marker};' if key=='return 0;' else f'do{{{marker};{key}}}while(0);'
        change(n,key,repl)
    if name==names[0]:
        lines[254]=inc('audit.inc')+lines[254]
        for n in (258,261,263,264,265,266,268,273,276,278,280,281,282):
            note(n,'ready','i' if n>258 else -1)
        for n in (392,395,401,402):note(n,'current','i' if n>392 else -1,key='goto stale;')
        for n in (422,425):note(n,'capture','i',key='goto fail;')
        for n in (416,429):note(n,'world')
    if name==names[1]:
        for n in (23,25):note(n,'refs',row='i' if n==25 else -1)
        for n in (60,61):note(n,'registry',key='return NULL;')
        for n in (63,66,69,74,75,82,86,90,92,95):
            note(n,'prepare',row='i' if 69<=n<=92 else -1,key='goto fail;')
    if name==names[2]:
        for n in (474,475,476,478):note(n,'build',key='goto done;')
        lines[476]+=' if(!g){c1first540.graphStage=failure.stage;c1first540.graphIndex=failure.index;}\n'
        for n in (513,515,516,517,518,521):note(n,'resource',key='goto done;')
        change(512,'cod1GraphBusy=1;', 'memset(&c1first540,0,sizeof(c1first540));c1first540.slot=-1;c1first540.row=-1;cod1GraphBusy=1;')
        change(523,'cod1GraphBusy=0;return ok;', 'cod1GraphBusy=0;if(!ok)C1D540Record();return ok;')
    if name==names[3]:
        change(2528,'itemRead=0','itemRead=0,step540=1')
        for n in (2531,2533,2537,2545):change(n,'goto done;',f'do{{step540={n};goto done;}}while(0);')
        # Preserve sequence and short circuit at all four calls.
        for n,m1,m2 in ((2542,2,3),(2543,4,5)):
            first='!G_Cod1NodeGraphStageMap(gscTestSession,gscTestId,&stage)' if n==2542 else '!G_Cod1NodeGraphPublish(gscTestSession,gscTestId,stage)'
            second='!GscTestGraphCurrent(1)'
            change(n,first,f'(step540={m1},{first})')
            change(n,second,f'(step540={m2},{second})')
        change(2552,'G_Cod1NodeGraphStageDiscard(stage);','G_Cod1NodeGraphStageDiscard(stage);G_Printf("[E0540] rejected step=%d\\n",step540);')
    new=''.join(lines)
    if b'\r\n'in data:new=new.replace('\n','\r\n')
    put(root/rel,new.encode())
for name in names:diagnostic(name)
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
