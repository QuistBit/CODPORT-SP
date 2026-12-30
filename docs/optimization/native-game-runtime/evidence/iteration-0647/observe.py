"""Temporary observations on the verified E0648 candidate. Preserve gameplay text."""
from pathlib import Path
import runpy,hashlib,json
w=Path('build/native-game-runtime/iteration-0647')
e=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
base=w.parent/'iteration-0646/candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def read(p):return json.loads(p.read_bytes())
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    data=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==read(folder/'MANIFEST.json')['files'][k],k
    return data
proof=json.loads(old(646,'BUILD_INPUTS.json'))
game=read(base.parent/'game-inputs.json')
assert proof['game_inputs']==pin(json.dumps(game,sort_keys=True,separators=(',',':')).encode())
assert proof['source']['after']['sha256']=='8f4d74345d150d9dab6ddaba8f33b4f170a17bc2d04a9798a6b98ccd8d2ddbf9'
for k,h in read(e/'PEERS.json').items():
    assert pin((e/k).read_bytes().replace(b'\r\n',b'\n'))=={n:h[n]for n in ('bytes','sha256')}
def raw(k):
    b=(base/k).read_bytes()
    assert pin(b)==game[k],k
    return b
def text(k):return raw(k).decode('utf-8-sig').replace('\r\n','\n')
def extra(k):return (e/k).read_text('utf-8-sig').strip('\n')+'\n'
def sub(s,k,v):
    assert s.count(k)==1,k
    return s.replace(k,v)
import difflib
prior=w.parent/'iteration-0645'
p645=json.loads(old(645,'BUILD_INPUTS.json'))
assert p645['observed_source']['before']==proof['source']['before']
for k in read(prior/'PEERS.json'):
    old(645,k)
for k in ('PEERS.json','observe.py','call.inc','end.inc','gate.inc','request.inc','session.inc','top.inc'):
    old(645,k)
previous=runpy.run_path(str(ev/'iteration-0645/observe.py'),run_name='verify')
assert json.loads(previous['out'])==read(prior/'edits.json')
edits={}
host='src/game/gsc_host/'
vm='src/game/cod1_gsc/'
def put(k,key,body):
    assert key and body and key!=body
    edits.setdefault(k,[]).append([key,body])
def render(k):
    s=text(k)
    for key,body in edits.get(k,[]):s=sub(s,key,body)
    return s
def delta(k,new):
    a=render(k).splitlines(keepends=True)
    b=new.replace('\r\n','\n').splitlines(keepends=True)
    for n in (2,4,8,16,32):
        pairs=[]
        for group in difflib.SequenceMatcher(a=a,b=b,autojunk=False).get_grouped_opcodes(n):
            key=''.join(a[group[0][1]:group[-1][2]])
            val=''.join(b[group[0][3]:group[-1][4]])
            pairs.append((key,val))
        if all(''.join(a).count(x)==1 and ''.join(b).count(y)==1 for x,y in pairs):break
    else:raise AssertionError(k)
    assert pairs
    for x,y in pairs:put(k,x,y)
    assert render(k)==''.join(b)
for k,actions in previous['edits'].items():
    for key,body in actions:
        assert body.count(key)==1
        put(k,key,body.replace('E0647','E0649'))
    if k not in proof['source']['changes']:
        old_text=(prior/'candidate-src'/k).read_text('utf-8-sig')
        assert old_text.replace('E0647','E0649')==render(k)
    else:
        assert k in (host+'g_cod1_actor_goal.inc',host+'g_cod1_actor_scripted_controller.inc')
assert len(edits)==10 and sum(map(len,edits.values()))==24
# Strict mode has no R232 selection. Observe three normal roots, without invoking them.
x=runpy.run_path(str(e/'x12/check.py'))
for k,h in x['PINS']['0645'].items():
    if k==x['VM']:continue
    assert pin(raw('src/game/'+k))['sha256']==h,k
key=vm+'gsc_fixture.c'
assert render(key).encode()==(prior/'candidate-src'/key).read_bytes()
delta(key,x['render'](render(key).encode()).decode())
assert render(key).count('[X12]')==3
# Keep the registration write. M13 adds three private placement reason bytes,
# M15 evaluates the dynamic center during the same pin. No route publication.
m13=runpy.run_path(str(e/'motion-m13/check.py'))
m15=runpy.run_path(str(e/'motion-m15/audit.py'))
for name,h in m15['PINS'].items():assert pin(raw('src/game/'+name))['sha256']==h,name
for name,new in m13['preview'](prior).items():
    k='src/game/'+name
    old_text=(prior/'candidate-src'/k).read_text('utf-8-sig')
    if name=='g_cod1_node_graph_stage.inc':
        line='  cod1NodePublication=receipt;\n'
        assert sub(text(k),line,'')==old_text
        anchor=';cod1GraphPublished=1;\n'
        assert sub(old_text,anchor,anchor+line)==text(k)
        both=m15['overlay'](new)
        new=sub(both,anchor,anchor+line)
        assert new.count(line)==1 and new.count('[M13]')==1 and new.count('[M15 ')==3
    else:assert name=='g_cod1_dynamic_path_graph.h' and text(k)==old_text
    delta(k,new)
# Use the two unchanged private GAME observers from verified A10.
a10=read(w/'A10.json')
assert a10['outputs']==read(e/'audio-a09/PLAN.json')['outputs']
for k,h in a10['outputs'].items():
    if not k.startswith('src/game/'):continue
    b=(w/'audio'/k).read_bytes()
    assert pin(b)==h and raw(k)==(w.parent/'iteration-0644/candidate-src'/k).read_bytes()
    delta(k,b.decode())
    assert render(k).replace('\n','\r\n').encode()==b
# The new samples follow the map lease validation and the committed goal.
k=host+'g_cod1_actor_map_ready.inc'
key='int G_Cod1MapControllerReady(const C1MCPrepared*row,int now,uint64_t generation){\n'
put(k,key,extra('early.inc')+key)
key=' if(!f->done)return 0;\n'
put(k,key,key+' E0649Early(&actual,generation);\n')
k=host+'g_cod1_actor_goal.inc'
key='    cod1Actors[lease.actorIndex].goal=goal;\n'
put(k,key,key+extra('node.inc'))
for k,actions in edits.items():
    source=render(k)
    for key,body in reversed(actions):source=sub(source,body,key)
    assert source==text(k)
assert len(edits)==14
out=(json.dumps(dict(edits=edits,new=[]),indent=2,sort_keys=True)+'\n').encode()
p=w/'edits.json'
if __name__!='verify' and not p.exists():p.write_bytes(out)
assert p.read_bytes()==out
print('observations',len(edits),sum(map(len,edits.values())),pin(out))
