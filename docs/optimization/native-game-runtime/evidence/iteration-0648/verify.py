"""Cross-check retained receipts independently of instruction execution."""
from boundary import *
from copy import deepcopy
from collections import Counter
import inspect
def read(name):return json.loads((w/name).read_bytes())
def current(name):return pin((w/name).read_bytes())
cases=read('CASES.json')
assert set(cases)==set(variations) and len(variations)==22
tickets={'pathfinder-flag0':read('BASE.json')}
for key in variations:
    name='trials/'+key+'.json'
    assert current(name)==cases[key]
    tickets[key]=read(name)
def check(name,t):
    defaults={k:v.default for k,v in inspect.signature(trial).parameters.items()}
    pars={**defaults,**variations.get(name,{})}
    assert name==t['label'] and t['sequence']==[1007,996]
    assert all(v==pars[k]for k,v in t.items() if k not in ('label','stores','sequence','trace'))
    start=name not in ('future','defer','occupied')
    nearest=start and name!='no_start'
    search=nearest and name!='no_goal'
    built=search and name!='gap'
    normal=built and name not in ('uninitialized','reset_look')
    slow=name in ('long','hi','above','neghi')
    code=int(name=='uninitialized')
    which='stationary' if not built or code else 'lower' if slow else 'upper'
    prefix=([] if name=='uninitialized' else ['init_path'])+('setgoalnode node_arg apply range applied '.split()*2)
    line='outer prepare sentient dispatch think9 selector selector_finish task_alive '.split()
    if name=='old_dead':line+='returned dispatch consume exit9 free_record'.split()
    else:line+='update free_record pop returned dispatch consume exit9'.split()
    line+='resume4 think4 perception ranking claim range consider_path'.split()
    if start:line+='path_request start nearest'.split()
    if nearest:line+='prepare_search nearest'.split()
    if search:line+=['search']
    if built:line+='build trace trace locomotion classify return_548af classified'.split()
    else:line+='no_path clear_goal_link'.split()
    suffix=[which]+'selector release_main vm_active notify unref clear_string clear_string time entry step'.split()
    assert phases(t)==prefix+line+suffix,name
    assert [r['node']for r in hits(t,'node_arg')]==[1007,996]
    assert [r['raw_target']for r in hits(t,'applied')]==[turn1,turn2]
    assert [r['range']for r in hits(t,'applied')]==[1,0]
    assert [r['flag']for r in hits(t,'range')]==[1,1,t['flag']]
    rows=t['trace']
    assert all(r['now']==24700 for r in rows[:len(prefix)])
    for r in rows[len(prefix):]:
        assert r['now']==24750 and r['assigned_yaw']==bits(90.) and r['raw_target']==turn2 and not r['range']
    assert hits(t,'task_alive')[0]['alive']==pars['alive']
    assert hits(t,'free_record')[0]['record']==1
    resumed=hits(t,'resume4')[0]
    assert (resumed['record'],resumed['count'],resumed['operation'],resumed['top'],resumed['state'])==(0,1,3,0,4)
    for r in rows[phases(t).index('think4'):]:
        assert not r['record'] and (r['top'],r['state'],r['count'])==(0,4,0)
    for r in hits(t,'consider_path')+hits(t,'path_request'):
        assert r['flags']==[bits(25.),1,1] and r['timeout']==pars['timeout']
    for j,r in enumerate(hits(t,'nearest')):
        assert (r['radius'],r['cap'],r['kind'],r['position'],r['found'])==(192,64,('start','goal')[j],(world,turn2)[j],int((nearest,search)[j]))
    if search:assert hits(t,'search')[0]['solver_args']==[1,1]
    if built:
        assert hits(t,'build')[0]['chain']==indices[::-1] and t['stores']==[[0x2005fc3b,4,0]]
        for j,r in enumerate(hits(t,'trace')):
            src=plan['traces'][j]
            assert src['ok']==1 and src['solid']==src['all']==0
            assert (r['service'],r['mask'],r['skip'])==(51,0x820011,2047)
            assert r['mins']==[-15,-15,18] and r['maxs']==[15,15,72]
            assert r['observed']==(r['start']==coordinates(src['from']) and r['end']==coordinates(src['to']))==normal
            if normal:assert r['fraction']==(scalar(src['fraction']) if t['support'] else 1)
        p=hits(t,'locomotion')[0]
        assert p['far']==int(not slow)==int(ds>=t['threshold']**2)
        assert p['kind']==1 and p['until']==0 and p['target']==turn2
        assert hits(t,'classified')[0]['result']==code
        for phase in ('locomotion','classify','classified','selector','step'):
            r=hits(t,phase)[-1]
            assert r['path']==7 and (r['words']==pin(expected))==normal and len(r['diff'])==(0 if normal else 9)
    else:assert t['stores']==[] and rows[-1]['path']==0
    key,token,cat,title={'stationary':(idle,0x198,7,'stop'),'upper':(idle-16,0x19a,1,'run'),'lower':(idle+16,0x199,1,'walk')}[which]
    assert [r['request'] for r in hits(t,'selector')]==[oldsource,key]
    assert [r['requested'] for r in hits(t,'selector')]==[4,cat]
    assert hits(t,'vm_active')[0]['active']==1
    for j,r in enumerate(rows[-11:]):
        assert r['source']==(oldsource if j<8 else key)
        assert r['handle']==(oldhandle if j<6 else newhandle if j==10 else 0)
        assert r['mode']==(4 if j<2 else cat)
    assert rows[-3]['time']==24700 and rows[-2]['token']==token
    return dict(name=name,request=title,category=cat,events=len(rows),built=built,same_path=normal,
        path_calls=len(hits(t,'path_request')),nearest_calls=len(hits(t,'nearest')),class_code=code if built else None,
        traces_match=normal and t['support'])
orders=[check(k,v) for k,v in tickets.items()]
counts=dict(Counter(r['request']for r in orders))
print('controlled order',counts,flush=True)
flow=read('FLOW.json')
assert set(flow)=={'pathfinder-flag0','uninitialized','reset_look'}
for k,r in flow.items():
    touch=r['touch']
    writes=[i[3]for i in touch if i[1]=='w']
    assert writes==['0x778','0x77c','0x778','0x77c','0x6fe' if k=='uninitialized' else '0x774']
    assert all(i[2]=='actor' for i in touch if i[1]=='w')
    assert [int(i[3],16) for i in touch if i[2]=='aux']==[0x50000+96*j+0x5c for j in range(1,36)]
    assert r['blocks'][-1]=='0x548c7' and any(v[3]=='0x6fe' and v[1]=='r'for v in touch)
dist=read('DISTANCE.json')
assert len(dist)==517
errors=Counter()
for args,row in zip(offsets(),dist):
    a,b0,v=args
    assert row[:-1]==list(map(bits,(*a,*b0,v)))
    x,y,z=[i-j for i,j in zip(a,b0)]
    sq=(z*z+y*y)+scalar(x)**2
    assert row[-1]==int(v*v<=sq)
    for label,q in [('all_double',z*z+y*y+x*x),('all_float_delta',scalar(z)**2+scalar(y)**2+scalar(x)**2),('rounded_sum',scalar(sq)),('xy_only',y*y+scalar(x)**2)]:
        errors[label]+=int((v*v<=q)!=row[-1])
    errors['strict']+=int((v*v<sq)!=row[-1])
assert dict(errors)==dict(all_double=16,all_float_delta=31,rounded_sum=18,xy_only=237,strict=12)
def predicted(code,far,until,link,x,y):
    if link:return idle+16*int(asfloat(x)**2+asfloat(y)**2>=1.),7
    if code==1:return idle,7
    if until and until-when<200:return idle,1
    return (idle-16 if far and not code else idle+16),1
s=read('SELECTOR.json')
params=set(product((0,1,2),(0,1),(0,when-1,when,when+1,when+199,when+200,when+201),(0,1),((0,0),(0,bits(1)-1),(bits(1),0),(bits(.75),bits(.75)))))
assert len(s)==len(params)==336
for code,far,time,link,x,y,req,cat in s:
    params.remove((code,far,time,link,(x,y)))
    assert (req,cat)==predicted(code,far,time,link,x,y)
cl=read('CLASSIFY.json')
params=set(product((None,(1,1),(1,2),(2,1),(2,2)),(2047,0),(4,1),(0,when,when+1),(0,1)))
assert len(cl)==len(params)==120
for peer,tail,cat,timer,link,code,out,when2,w74,w78,w7c in cl:
    params.remove((tuple(peer)if peer else None,tail,cat,timer,link))
    early=bool(link or timer>when)
    assert code==int(early or (tail!=2047 and cat!=1))
    assert out==(tail if early else 2047) and when2==(when+50 if link and timer<=when else timer)
    assert w74==w78==w7c==0
rejects=[]
for phase,key in [('node_arg','node'),('applied','range'),('outer','assigned_yaw'),('task_alive','alive'),('free_record','record'),
 ('resume4','count'),('think4','state'),('perception','now'),('range','flag'),('consider_path','timeout'),
 ('nearest','found'),('trace','skip'),('trace','fraction'),('trace','observed'),('locomotion','far'),('locomotion','kind'),
 ('classified','result'),('selector','requested'),('notify','source'),('unref','handle'),('clear_string','handle'),
 ('time','time'),('entry','token'),('step','handle'),('step','path'),('step','op')]:
    key0='pathfinder-flag0'
    corrupt=deepcopy(tickets[key0]);target=hits(corrupt,phase)[-1]
    target[key]='wrong' if key=='op' else target[key]+1
    try:check(key0,corrupt)
    except AssertionError:rejects.append(phase+'.'+key)
    else:raise AssertionError((phase,key))
assert len(rejects)==26
matrix=dict(distance=len(dist),selector=len(s),classify=len(cl))
out=dict(scenarios=len(orders),observations=sum(i['events']for i in orders),variants=orders,totals=counts,
    distance=dict(xy=d2,xyz=d3,lo=asfloat(low),hi=asfloat(low+1),wrong_predictions=dict(errors)),slices=matrix,
    rejected=rejects,flow={name:dict(blocks=len(f['blocks']),accesses=len(f['touch']))for name,f in flow.items()},
    route_match=sum(r['same_path']for r in orders),both_trace_match=sum(r['traces_match']for r in orders))
save(w/'ORDER.json',out)
local=['BASE.json','CASES.json','FLOW.json','DISTANCE.json','SELECTOR.json','CLASSIFY.json']
assert pair['abi']==[86,61] and pair['protocol']==61
build=dict(status='PATHFINDER_RETAINED_GAIT_COMPARISON_AND_SAME_TICK_REQUEST_UNDER_CONTROLLED_INPUTS',iteration=648,experiment='E0650',parent='E0649',
    source=entry['source_set'],observed_source=entry['observed_source'],private_hashes={k:current(k) for k in local},
    console=entry['private_hashes']['console.log'],path=pin(expected),order=current('ORDER.json'),reference=pin(raw),
    query=plan['request'],walkdist=plan['state']['walkdist'],abi=pair['abi'],protocol=pair['protocol'],
    compiled=False,live_attempt=False,perception_confirmed=False,real_main_confirmed=False)
save(w/'BUILD_INPUTS.json',build)
print(out['scenarios'],out['observations'],out['totals'],matrix,out['route_match'],out['both_trace_match'],len(rejects),flush=True)
