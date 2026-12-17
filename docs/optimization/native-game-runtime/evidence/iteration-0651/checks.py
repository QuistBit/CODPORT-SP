"""Independent negative controls. Check the content separately from the whole-log digest."""
from pathlib import Path
import copy,hashlib,json,math,runpy,sys
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
w=Path('build/native-game-runtime/iteration-0651').resolve()
rdir=Path('build/native-campaign-runtime/e0653-context-cycle')
def read(p):return json.loads(p.read_bytes())
def sha(data):return hashlib.sha256(data).hexdigest()
raw=(rdir/'profile/main/console.log').read_bytes()
result=read(here/'ENTRY.json')
assert sha(raw)==result['private_hashes']['console.log']['sha256']=='de0fb46d6cc818b75a2b8c871e4801dea6e00a36ff8a50a0ab1570686218c547'
ctx=runpy.run_path(str(here/'context.py'))
reader=runpy.run_path(str(here/'audio-a19/receive.py'))
mix=runpy.run_path(str(here/'mixer.py'))
delta=runpy.run_path(str(here/'audio_delta.py'))
views=delta['review']()
p=result['pathfinder']
assert p['context']==ctx['verify'](raw)
proof=mix['verify'](w,rdir,raw,sha(raw))
assert p['loop_retirement']['diagnostic']==proof
assert [proof['counts'][k] for k in ('A06 G','A06 CG','A07')]==[
 dict(COMMIT=2,PRIOR=3,REPLY=4,REPORT=4,SEND=4),
 dict(QUEUE=4,UPDATE=3,COMPARE=2,REFRESH=132,STOP=1,ACK=4),
 dict(PIN=3,PUBLISH=3,DROP=1)]
owner=views['src/client/snd_cod1_loaded_owner.inc']
assert owner.count(b't->drop=1;t->valid=SLD_ResourceCurrent(lane);')==1
assert owner.count(b't->valid=')==1 and owner.count(b't->drop=')==1
assert proof['direct']['valid']==proof['direct']['drop']=='0'
assert proof['first']['start']==246702 and proof['last']['last']==521875
assert [proof['a19'][k]for k in ('blocks','pre','revisit','count','seen')]==[405,0,127,1324333,1330558]
assert proof['report']['t']==18450 and proof['ack']['t']==18250
assert proof['first']['res']==123 and proof['first']['cookie']==1
assert proof['a19']['resource']['first']==5 and proof['a19']['resource']['slot']==0
for position in p['context']['distances']:
    assert position['interval']==96. and position['personal']==40.
    assert [z['slot']for z in position['peers']]==[0,536,537]
    player,*actors=position['peers']
    for key in ('current_xy_abs_z','trajectory_xy_abs_z'):
        assert player[key][1]>170 and all(x[key][0]>3800 for x in actors)
assert [z['category'] for z in p['context']['distances']]==[0,4]
assert [z['near']for z in p['context']['distances']]==[1,0]
assert [z['player']for z in p['context']['snapshots']]==[2,2]
assert all(z['blocked53330']==['unknown:11d0'] and not z['peer_hits_on_self'] for z in p['context']['snapshots'])
assert [z['blocked53500']for z in p['context']['snapshots']]==[
 ['unknown:11d0','unknown:770','0:trajectory-split'],
 ['unknown:11d0','unknown:770','178:trajectory-split','0:trajectory-split','536:trajectory-split','537:trajectory-split']]
assert p['context']['first']['members'][1]['attackers']==2
assert p['context']['first']['members'][1]['bias']==2**32-150
refused={}
def reject(key,fn,*args):
    try:fn(*args)
    except (ValueError,TypeError,AssertionError,KeyError,IndexError,AttributeError,StopIteration) as ex:
        assert key not in refused
        refused[key]=type(ex).__name__
        return
    raise AssertionError('accepted '+key)
def change(tag,part,repl):
    lines=raw.splitlines(keepends=True)
    loc,=[i for i,line in enumerate(lines)if line.startswith(('['+tag+']').encode()) and part.encode() in line]
    lines[loc]=lines[loc].replace(part.encode(),repl.encode(),1)
    data=b''.join(lines)
    assert data!=raw
    return data
for tag,part,repl in [
 ('M24 H','0 1 20 1200','0 1 21 1200'),('M24 H','1 1 491 24750','1 1 491 24700'),
 ('M24 H','1 1 491 24750','0 1 491 24750'),('M24 E','51ce4545','51ce4544'),
 ('M24 H','0 1 20 1200 0 2 4','0 1 20 1200 0 1 4'),
 ('M20 H','4b0 1 14 1 b2','4b0 1 14 1 b3'),('M20 M','c47565aa','c47565ab'),
 ('E0653 GATE','dobj=1','dobj=0'),('E0653 GATE','models=0','models=1'),
 ('E0653 GATE','pubTree=2','pubTree=3'),('E0653 GATE','actor=0','actor=1'),
 ('M22','status=no-published-composition','status=conditional'),('M22','issued=0','issued=1'),
 ('M22','chosen=0','chosen=2'),('M22','t=1200','t=1250')]:
    reject('context '+part+' -> '+repl,ctx['verify'],change(tag,part,repl))
for tag,part,repl in [
 ('A18 ADD','bound=1','bound=0'),('A18 ADD','nz=1324333','nz=1330559'),
 ('A18 ADD','cookie=1','cookie=2'),('A18 ADD','slot=0','slot=1'),
 ('A18 ADD','first=5','first=4'),('A18 ADD','seen=1330558','seen=1330559'),
 ('A16 LIFE','blocks=405','blocks=100'),('A16 LIFE','pre=0','pre=1'),
 ('A16 LIFE','end=521875','end=521874'),('A01 STOP','before=1','before=0'),
 ('A01 STOP','drop=0','drop=1'),('A07','DROP n=7','DROP n=8'),
 ('A07','PUBLISH n=4','PUBLISH n=3'),('A06 CG','ACK n=146','ACK n=145'),
 ('A06 G','REPORT n=17','REPORT n=18'),('E0607 STOP','ok=1','ok=0')]:
    data=change(tag,part,repl)
    reject('audio '+part,reader['receive'],data,sha(data))
data=change('A18 ADD','nz=1324333','nz=0')
assert reader['receive'](data,sha(data))['mixer']=='ZERO_ADDITION'
parts=[f.read_bytes()for f in (rdir/'report.json',w/'PAIR.json',w/'plan.txt',w/'startup.jsonl')]
reject('log digest',reader['receive'],raw,'0'*64,*parts)
for n in range(4):
    corrupt=list(parts)
    if n<2:
        obj=json.loads(parts[n])
        if n==0:obj['owned_child_reaped']=False
        else:obj['artifacts']['qagamex86.dll']['sha256']='0'*64
        corrupt[n]=json.dumps(obj).encode()
    else:corrupt[n]=b'\n'.join(parts[n].splitlines()[:-1])
    reject('envelope '+str(n),reader['receive'],raw,sha(raw),*corrupt)
for key,d in read(here/'DELTA.json')['changes'].items():
    bad=copy.deepcopy(d)
    bad['edits'][0][3]+='X'
    reject('recipe '+key,delta['apply'],bad,(w/'candidate-src'/key).read_bytes())
r=dict(log=sha(raw),refusals=refused,count=len(refused),zero_mixer='ZERO_ADDITION',
       dependency_inputs=len(views),direct_stop_one_voice=True,delivery_proved=False)
assert len(refused)==41
buf=(json.dumps(r,sort_keys=True,indent=2)+'\n').encode()
if w==here and not (w/'CHECKS.json').exists():(w/'CHECKS.json').write_bytes(buf)
assert (here/'CHECKS.json').read_bytes()==buf
print('negative controls',len(refused),'zero correctly separated','verified inputs',len(views))
