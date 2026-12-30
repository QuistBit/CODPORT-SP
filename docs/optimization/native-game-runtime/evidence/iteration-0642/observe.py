"""M07 input rebase and scoped controller observations. All original branches remain."""
from pathlib import Path
import runpy,hashlib,json
w=Path('build/native-game-runtime/iteration-0642')
e=Path(__file__).parent
base=w.parent/'iteration-0641/candidate-src'
proof=json.loads((e/'REVIEW.json').read_bytes())
game=json.loads((base.parent/'game-inputs.json').read_bytes())
def sha(data):return hashlib.sha256(data).hexdigest()
for k,h in proof['files'].items():
    assert sha((e/k).read_bytes().replace(b'\r\n',b'\n'))==h,k
assert proof['files']['motion-m07/observe.py']=='a832f5b2f1cd1d422ac8ea6c3f7e391bcd1e34e3f55378b71ee876caa32e0d01'
m=runpy.run_path(str(e/'motion-m07/observe.py'))
assert set(proof['current'])==set(m['PINS']['E0640'])
assert {k:v for k,v in proof['current'].items() if v!=m['PINS']['E0640'][k]}==proof['delta']
assert set(proof['delta'])=={m['SELECT'],m['HOST']+'map_select.inc'}
for k,h in proof['current'].items():
    assert game[k]['sha256']==h==sha((base/k).read_bytes()),k
m['PINS']['E0643']=proof['current']
sites=m['plan'](base,'E0643')
assert len(sites)==4 and sum(len(t['actions']) for t in sites.values())==6
edits={}
def inject(k,anchor,after,block):
    assert game[k]['sha256']==sha((base/k).read_bytes()),k
    source=(base/k).read_text('utf-8-sig')
    assert source.count(anchor)==1,anchor
    assert block.strip() and block.isascii()
    edits.setdefault(k,[]).append([anchor,anchor+block if after else block+anchor])
for k,r in sites.items():
    text=(base/k).read_text('utf-8-sig')
    rows=text.splitlines(keepends=True)
    for action in r['actions']:
        anchor=rows[action['line']-1]
        block=action['insert'].replace('\r\n','\n')
        if k==m['VM']:
            # The declaration in gsc_vm_r243_scripted_prefix follows this include.
            block=block.replace('static uint64_t m07Runtime;','extern void __cdecl G_Printf(const char *,...);\n        static uint64_t m07Runtime;')
        inject(k,anchor,action['after'],block)
host='src/game/gsc_host/'
def extra(name):return (e/name).read_text('utf-8-sig').strip('\n')+'\n'
inject(host+'g_cod1_actor_map_ready.inc','int G_Cod1MapControllerReady(const C1MCPrepared*row,int now,uint64_t generation){\n',False,extra('post.inc'))
frame=host+'g_cod1_map_controller_frame.inc'
inject(frame,'static int GscMapControllerFrames(int now,int(*expired)(void),char*error,size_t cap){\n',False,
       'extern void E0644ControllerEvidence(const cod1ActorLease_t*,uint64_t,int,const GscActorControllerPrefixRun*);\n')
inject(frame,'  int ready=G_Cod1MapControllerReady(&row,now,c->q.generation);\n',True,extra('gate.inc'))
inject(frame,'      !run.selection_serial||!run.main_receipt||!run.task_serial||!run.main_status)return 0;\n',True,
       '   E0644ControllerEvidence(&row.lease,c->q.generation,ready,&run);\n')
inject(host+'g_cod1_turret_host.inc','  if(!a->scriptedController.entered||a->scriptedController.invalid||a->scriptedController.resumed4||\n',False,extra('queue.inc'))
for k,actions in edits.items():
    source=(base/k).read_text('utf-8-sig')
    for key,body in actions:
        assert source.count(key)==1
        source=source.replace(key,body)
    for key,body in reversed(actions):
        assert source.count(body)==1
        source=source.replace(body,key)
    assert source==(base/k).read_text('utf-8-sig')
assert len(edits)==7 and sum(map(len,edits.values()))==11
out=(json.dumps(dict(edits=edits,new=[]),indent=2,sort_keys=True)+'\n').encode()
p=w/'edits.json'
if __name__!='verify' and not p.exists():p.write_bytes(out)
assert p.read_bytes()==out
print('M07 and controller insertions',len(edits),sum(map(len,edits.values())),sha(out))
