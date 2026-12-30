"""Mutate private copies and re-hash. The original journal stays immutable."""
from pathlib import Path
import runpy,hashlib,json,re
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).parent
root=Path('build/native-game-runtime/iteration-0657')
def sha(b):return hashlib.sha256(b).hexdigest()
raw=Path('build/native-campaign-runtime/e0659-init-binding/profile/main/console.log').read_bytes()
d=json.loads((here/'ENTRY.json').read_bytes())
assert sha(raw)==d['private_hashes']['console.log']['sha256']
origin=runpy.run_path(str(here/'origin.py'))['projection']
play=runpy.run_path(str(here/'sound.py'))['verify']
assert json.loads(json.dumps(origin(raw,sha(raw))))==d['pathfinder']['first_visit']
assert play(raw,sha(raw))==d['pathfinder']['loop_retirement']
def changed(data,prefix,k,new,index=0):
    a=data.splitlines(True)
    ids=[i for i,line in enumerate(a)if line.startswith(('['+prefix+' ').encode())]
    n=ids[index]
    b=next(s for s in a[n].split() if s.startswith((k+'=').encode()))
    u=(k+'='+new).encode()
    assert b!=u and a[n].split().count(b)==1,(k,b)
    a[n]=a[n].replace(b' '+b,b' '+u,1)
    return b''.join(a)
def deny(fn,b):
    assert b!=raw
    try:fn(b,sha(b))
    except (AssertionError,ValueError):return
    raise AssertionError('modified evidence unexpectedly accepted')
seed=[]
def reject(fn,prefix,index,edits):
    for k,value in edits.items():
        try:deny(fn,changed(raw,prefix,k,str(value),index))
        except AssertionError as exc:raise AssertionError((prefix,index,k,value))from exc
        seed.append([prefix,index,k,value])
reject(origin,'X42] start',0,dict(slot=177,p=1099,h=1151,f=20,epoch=2,session=0,grant=1))
for index in (0,1):
    reject(origin,'X42] sample',index,dict(slot=179,n=1-index,rc=-1,phase=1,check=0,miss=401,event=1,
        p=1110,h=1200,f=0,epoch=0,alloc=2,session=2,early=3,program=0,runtime=2,catalog=2,actor=2,
        identity=2,controller=4,aux=3,init=102,tree=3,record=2))
    reject(origin,'X48]',index,dict(n=1-index,h=1151,slot=177,alloc=2,sid=2,actor=2,k=0,next=2,sel=2,
        task=33,receipt=3,status=3,refs=1,pins=1,retired=1,grant=1))
reject(origin,'X42] route',0,dict(slot=176,outer=176,edge=624,prior=430,entry=0,entered=1,record=1,
      motion=1,link=0,terminal=0,passed=0,role=2,ai=0,openP=1000,openH=1151,openF=18,grant=1))
reject(origin,'X42] finish',0,dict(slot=177,p=1070,h=1200,f=0,visits=2,inuse=2,grant=1))
reject(origin,'M48]',0,dict(t=1100,outer=177,role=2,slot=179,serial=2,status=4,valid=0,prev=1099,frame=18,
       ai=0,handle=-1,gen=2,epoch=2,stamp=0,grant=1,input='ff800000,4283fd60',
       goal='428400ff',world='41840000',projected='4283fd60,00000001,4283fd60'))
reject(origin,'E0659] actor',0,dict(serial=2,count=2,team=2,queries=1,grant=1))
reject(origin,'E0659] plan',0,dict(gen=2,serial=1,life=2,known=0,enemy=1,favorite=1,goal=1,deadline=1100,
     frame=1,done=1,open=1,models=0,cached=1,grant=1))
reject(origin,'E0659] input',0,dict(base=0,yawbase=0,height='42000000',lean='3f800000',target='00000000,00000000,00000000',
     angles='00000000,42840001,00000000',limit='40800000',threshold='00000000',grant=1))
reject(origin,'E0659] result',0,dict(h=1151,forward='00000000,00000000,00000000',end='ff800000,00000000,00000000',
    issued=1,queries=1,observed=1,visible=1,stamp=1200,chosen=1,score=0,delayed=0,grant=1))
reject(origin,'E0659] held',0,dict(slot=177,f=18,start=0,rc=-1,after=0,checks=3,miss=1,grant=1))
movement=len(seed)
reject(play,'A06 CG]',-1,dict(s=9,t=18185,lost=1,id=179,g=3,live=1,c=0,j=1,inc=5))
reject(play,'A06 CG]',-2,dict(x=9,y=6,c=0))
reject(play,'E0607 STOP]',0,dict(ok=0,owner=177,time=18185))
reject(play,'E0607 RETIRE]',0,dict(active=1,audible=1))
groups=[]
for prefix in ('[X48]','[X42] sample','[M48]','[E0659] result','[A06 CG]'):
    fn=play if 'A06' in prefix else origin
    rows=raw.splitlines(True)
    pos=next(i for i,s in enumerate(rows) if s.startswith(prefix.encode()))
    deny(fn,b''.join(rows[:pos]+rows[pos+1:]))
    deny(fn,b''.join(rows[:pos+1]+rows[pos:]))
    rows[pos],rows[pos+1]=rows[pos+1],rows[pos]
    deny(fn,b''.join(rows))
    groups.append(prefix)
result=dict(rejected=len(seed)+3*len(groups),changed=movement,audio=len(seed)-movement,removed_duplicated_swapped=groups,controls=seed)
target=root/'CHECKS.json'
if here.resolve()==root.resolve() and not target.exists():
    target.write_bytes((json.dumps(result,indent=2,sort_keys=True)+'\n').encode())
assert json.loads((here/'CHECKS.json').read_bytes())==result==json.loads(target.read_bytes())
print('INIT',movement,'sound',len(seed)-movement,'ordering',len(groups)*3,'total',result['rejected'])
