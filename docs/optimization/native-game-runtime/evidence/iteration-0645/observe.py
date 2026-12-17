"""Temporary observations on the verified E0646 candidate. Preserve gameplay text."""
from pathlib import Path
import runpy,hashlib,json
w=Path('build/native-game-runtime/iteration-0645')
e=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
base=w.parent/'iteration-0644/candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def read(p):return json.loads(p.read_bytes())
def old(n,k):
    folder=ev/f'iteration-{n:04d}'
    data=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==read(folder/'MANIFEST.json')['files'][k],k
    return data
proof=json.loads(old(644,'BUILD_INPUTS.json'))
game=read(base.parent/'game-inputs.json')
assert proof['game_inputs']==pin(json.dumps(game,sort_keys=True,separators=(',',':')).encode())
assert proof['source']['after']['sha256']=='c91f137eface433d15b11f07f649fb1c0f4a5b6edaf557d1d1070b554ad04e56'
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
# Use the validated observation generator of E0644. The only modified GAME
# sources since its unobserved base are the two fixes from E0646.
previous=ev/'iteration-0642'
for k in ('observe.py','REVIEW.json','motion-m07/observe.py','motion-m07/pins.json','post.inc','gate.inc','queue.inc'):old(642,k)
prior=runpy.run_path(str(previous/'observe.py'),run_name='verify')
assert set(proof['source']['changes'])=={'src/game/gsc_host/g_cod1_actor_'+x+'.inc' for x in ('goal','scripted_controller')}
assert json.loads(old(641,'BUILD_INPUTS.json'))['source']['after']==proof['source']['before']
edits={}
def inject(k,anchor,after,block):
    assert text(k).count(anchor)==1,anchor
    assert block.strip() and block.isascii() and block not in text(k)
    edits.setdefault(k,[]).append([anchor,anchor+block if after else block+anchor])
host='src/game/gsc_host/'
vm='src/game/cod1_gsc/'
for k,actions in prior['edits'].items():
    for anchor,body in actions:
        assert body.count(anchor)==1
        block=body.replace(anchor,'').replace('E0644','E0647')
        after=body.startswith(anchor)
        assert after or body.endswith(anchor)
        # Sample BEFORE the new first write, including the raw assignment.
        if k==host+'g_cod1_actor_goal.inc' and 'defaults.cell0020=' in anchor:
            assert not after and 'M07Sample prior07;' in block
            anchor='    if(applyPosition){\n'
            assert text(k).index(anchor)<text(k).index('        memcpy(s->rawGoal.position,applied.goal,12);')
        inject(k,anchor,after,block)
# X11 uses exact input digests and line anchors. Reconcile both sides of
# the shared update line, then verify every byte against the independent render.
x=runpy.run_path(str(e/'x11/anchors.py'))
files={k:raw('src/game/'+k) for k in x['PINS']}
render=x['render'](files)
for k,actions in x['PLAN'].items():
    f='src/game/'+k
    lines=text(f).splitlines(keepends=True)
    s=text(f)
    for line,anchor,after,block in actions:
        key=lines[line-1]
        assert anchor in key
        for pad in range(1,8):
            if text(f).count(key)==1:break
            key=''.join(lines[line-1-pad:line] if after else lines[line-1:line+pad])
        inject(f,key,after,block+'\n')
        s=sub(s,key,key+block+'\n' if after else block+'\n'+key)
    assert s==render[k].decode('utf-8-sig').replace('\r\n','\n'),k
inject(vm+'gsc_fixture.c','    r->started=1;\n',True,'    extern void __cdecl G_Printf(const char *,...);\n'+extra('x10/observe.inc'))
inject('src/game/'+x['SESSION'],'int gsc_session_r237_frame_view(const GscSession *s,uint64_t id,GscR237FrameView *out) {\n',False,extra('session.inc'))
# Keep the existing planner's lease, production graph/kernel and callbacks.
# Only the observer receives the plan. Omit both publication blocks.
route=text(host+'g_cod1_actor_route.inc')
stage=route[route.index('int G_Cod1ActorRoutePublish('):route.index('    /* After the last graph/world fence')]
stage=sub(stage,'int G_Cod1ActorRoutePublish(','static int E0647Stage(')
stage=sub(stage,'C1PNActorRouteResult*out','cod1ActorRouteGraphPlan_t*out')
stage=sub(stage,'{ActorRouteSight,ActorRouteTrace,ActorRouteCurrent,&call}','{E0647Sight,E0647Trace,ActorRouteCurrent,&call}')
stage=sub(stage,'    actor->pathPlanning=1;',extra('request.inc')+'    actor->pathPlanning=1;')
assert stage.count('G_Cod1NodeGraphPlanActorPath(')==1
block=extra('top.inc')+stage+extra('end.inc')
assert 'G_Cod1ActorRoutePublish(' not in block
assert not any(k in block for k in ['actor->pathGraphReceipt=','sentient->observation54=','memcpy(actor->defaults.pathWords,','sentient->nearestGraphReceipt='])
inject(host+'g_cod1_actor_map_ready.inc','int G_Cod1MapControllerReady(const C1MCPrepared*row,int now,uint64_t generation){\n',False,block)
frame=host+'g_cod1_map_controller_frame.inc'
inject(frame,'static int GscMapControllerFrames(int now,int(*expired)(void),char*error,size_t cap){\n',False,extra('gate.inc'))
inject(frame,' while(c->controller<c->count){\n',False,
       ' if(!c->controller){extern void E0647History(const C1MCPrepared*,unsigned,uint64_t);\n  E0647History(c->owners,c->count,c->q.generation);}\n')
# Append immediately after the prefix and its existing identity checks.
call='      !run.selection_serial||!run.main_receipt||!run.task_serial||!run.main_status)return 0;\n'
for i,(anchor,body) in enumerate(edits[frame]):
    if anchor==call:
        assert 'E0647ControllerEvidence(' in body
        edits[frame][i]=[anchor,body+extra('call.inc')]
        break
else:raise AssertionError
for k,actions in edits.items():
    source=text(k)
    for key,body in actions:source=sub(source,key,body)
    if k==frame:
        assert source.index('    E0647Preview(')<source.index('  ++c->controller;')
    for key,body in reversed(actions):source=sub(source,body,key)
    assert source==text(k)
assert len(edits)==10 and sum(map(len,edits.values()))==24
out=(json.dumps(dict(edits=edits,new=[]),indent=2,sort_keys=True)+'\n').encode()
p=w/'edits.json'
if __name__!='verify' and not p.exists():p.write_bytes(out)
assert p.read_bytes()==out
print('observations',len(edits),sum(map(len,edits.values())),pin(out))
