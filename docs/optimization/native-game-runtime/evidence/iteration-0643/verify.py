"""Verify the stored reference experiments without repeating the emulator."""
from source import *
from collections import Counter
import re,math,copy
e=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=h(b))
def canonical(p):return p.read_bytes().replace(b'\r\n',b'\n').rstrip()+b'\n'
def json_bytes(data):return (json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def seal(name,data):
    if e.resolve()==w.resolve() and not (w/name).exists():save(w/name,data)
    assert canonical(e/name)==json_bytes(data)==(w/name).read_bytes()
component=w.parent/'iteration-0641'
earlier=json.loads(prior('BUILD_INPUTS.json',641))
game_inputs=read(component/'game-inputs.json')
assert pin(json.dumps(game_inputs,sort_keys=True,separators=(',',':')).encode())==earlier['game_inputs']
keys={}
def src(name):
    key='src/game/'+name
    data=(component/'candidate-src'/key).read_bytes()
    keys[key]=pin(data)
    assert keys[key]==game_inputs[key]
    return data.decode('utf-8-sig')
names=re.findall(r'"([a-z0-9_]+)"',src('cod1_gsc/gsc_script_roots.h'))
assert len(names)==21
catalog={}
for i,name in enumerate(names):
    p=0x2fe21+15*i+(3 if i>=16 else 0)
    assert image[p]==0x68 and image[p+5]==0xbb and image[p+10]==0xe8
    assert (p+15+struct.unpack_from('<i',image,p+11)[0])==0x2fdb0
    assert u(image,p+1)==0x202dfa30+8*i and z(u(image,p+6))==name
    catalog[u(image,p+1)]=name
assert [catalog[n] for n in (oldsource,idle,idle-16,idle+16)]==['scripted','stop','run','walk']
def order(text,*parts):
    offset=0
    for part in parts:offset=text.index(part,offset)+len(part)
command=src('gsc_host/g_cod1_actor_goal.inc').split('static int ActorGoalInvoke(',1)[1]
order(command,'if(placed.status==1){','C1PostinitTargetApply(&applied,placed.position)',
      'nodes->validate','nodes->read','memcpy(goal.position,value.vector','last=G_Cod1TrainingPlacedGoal(',
      'if(placed.status==1){','memcpy(s->rawGoal.position,applied.goal,12);','a->rawGoalCell078f=applied.cell78f;',
      'defaults.cell0020=placed.status==1?placed.yaw:-1.0f;','cod1Actors[lease.actorIndex].goal=goal;')
control=src('gsc_host/g_cod1_turret_host.inc').split('int FoleyPrivateQueuedController(',1)[1]
order(control,'if(!a->scriptedController.selectionSerial)','a->scriptedController.currentSource==1',
      '!a->scriptedController.entered||a->scriptedController.invalid||a->scriptedController.resumed4||')
registry=src('gsc_host/g_cod1_actor_registry.inc')
order(registry,'life[(0x35c-0x26c)/4] = UINT32_C(0x7ff)','path[(0x6fc-0x374)/4] = UINT32_C(0x07ff0000)',
      'path[(0x724-0x374)/4] = UINT32_C(0x47000000)','data.actor.cell074c = 3.0f;')
assert 'C1TargetRange(v.position,target,v.radius)' in src('g_cod1_actor_postinit_target.h')
assert 'm->currentSource==1||m->currentSource==2' in src('gsc_host/g_cod1_actor_locomotion_select.inc')
assert 'r243_replace_main' in src('cod1_gsc/gsc_vm_r243_controller_driver.inc')
assert receipt['source_set']==earlier['source']['after']
assert receipt['failed']['guard']=='a->scriptedController.resumed4'
assert [r['I']['assignment']for r in g['groups']]==[0,1,1,2,2]
for r in g['groups']:
    assert [r['P']['raw'+k]['value'] for k in 'XYZ']==raw_before
    assert r['P']['inRange']==1
review=read(e/'REVIEW.json')
assert review['prior']==h(prior('ENTRY.json')) and review['motion']['evidence']['sha256']==receipt['private_hashes']['console.log']['sha256']
def expect(r,**fields):
    for k,v in fields.items():assert r[k]==v,(k,r[k],v)
def verify(t):
    rows=t['trace']
    def each(key):return hits(t,key)
    def one(key):
        r,=each(key)
        return r
    def before(*seq):
        n=-1
        for key in seq:n=ops.index(key,n+1)
    ops=phases(t)
    goals=t['sequence']
    assert len(each('applied'))==len(each('apply'))==len(each('setgoalnode'))==len(goals)
    assert [z['node'] for z in each('node_arg')]==goals
    assert all(r['now']==24700 for r in rows[:ops.index('outer')])
    assert all(r['now']==24750 for r in rows[ops.index('outer'):])
    assert len(each('range'))==1+sum(not j or goals[j-1]!=c for j,c in enumerate(goals))
    assert len(each('dispatch'))==2 and len(each('outer'))==1
    assert len(each('selector')) in (1,2)
    for r,choice in zip(each('applied'),goals):
        expect(r,target=(world,turn1,turn2)[choice],range=int(choice!=2),yaw=0xbf800000,caller_return=0x20074471,state=9)
    for r in each('range')[:-1]:expect(r,caller_return=0x20073a71,flag=1,state=9)
    before('setgoalnode','apply','applied','outer','prepare','sentient','dispatch','think9',
           'selector','selector_finish','returned','dispatch','consume','exit9','resume4','think4',
           'perception','ranking','claim','range')
    assert not each('tail') and not each('alternate')
    holder=one('think9')['handle']
    expect(each('selector')[0],request=oldsource,source=oldsource,same=True,force=0,caller_return=0x2005767d)
    expect(one('returned'),value=1,count=1,operation=3,top=1,state=9,future=0,handle=holder)
    expect(one('exit9'),top=1,state=9,future=0,count=1,operation=3)
    expect(one('resume4'),top=0,state=4,future=0,count=1,record=0,handle=holder,source=oldsource)
    expect(one('think4'),count=0,operation=0,record=0,top=0,state=4,source=oldsource,
           request=0,handle=holder,caller_return=0x2004e597,mode=4,force=0)
    assert len(each('task_alive'))==int(bool(holder))
    assert len(each('update'))==len(each('pop'))==int(bool(holder and t['alive']))
    if t['initial']:
        if holder and t['alive']:
            before('task_alive','update','free_record','pop','returned')
            expect(one('free_record'),caller_return=0x200138b5)
            expect(one('pop'),record=0)
        else:
            before('returned','consume','exit9','free_record','resume4')
            expect(one('free_record'),caller_return=0x20057626)
    else:assert not each('free_record')
    last=goals[-1]
    target=(world,turn1,turn2)[last]
    flag=t['flag']
    expect(each('range')[-1],target=target,caller_return=0x2006546e if flag else 0x2006545a,flag=flag,range=int(last!=2))
    test=bool(last==2 or last==1 and not flag)
    request=test and not t['delayed'] and not t['blocked']
    assert len(each('consider_path'))==int(test)
    assert len(each('path_request'))==len(each('start'))==int(request)
    if test:expect(one('consider_path'),flags=[0x41c80000,1,1],caller_return=0x20065482)
    if request:
        before('claim','range','consider_path','path_request','start','nearest')
        expect(one('path_request'),target=target,flags=[0x41c80000,1,1],path=0,caller_return=0x20052044)
        expect(each('nearest')[0],kind='start',position=world,radius=192,cap=64,caller_return=0x2007364a)
        if len(each('nearest'))>1:
            assert len(each('nearest'))==2
            expect(each('nearest')[1],kind='goal',position=target,radius=192,cap=64,caller_return=0x2005ff6d)
    else:assert not each('nearest')
    if each('search'):
        before('start','nearest','prepare_search','nearest','search')
        expect(one('search'),solver_args=[1,1],position=world,target=target,caller_return=0x2005ffb7)
    if each('build'):
        pathlen=2 if t['graph']=='direct' else 3
        assert t['graph'] in ('direct','bend')
        before('search','build','locomotion','classify')
        expect(one('build'),chain=[0,2] if pathlen==2 else [0,1,2])
        expect(one('locomotion'),target=turn2,kind=1,far=int(math.dist(turn2,world)>t['threshold']),path=pathlen,until=0)
        if 'stores' in t:assert t['stores']==[[0x2005fc3b,4,0]]
        for r in each('trace'):expect(r,service=51,mask=0x820011,skip=2047)
    if t.get('initialize'):
        before('init_path','setgoalnode')
        expect(one('outer'),tail=0 if t.get('tail_zero') else 2047,look=0 if t.get('trim') else 0x47000000)
    result=None
    if each('classified'):
        result=one('classified')['result']
        assert result in (0,1)
        if 'initialize' in t:
            assert result==int(not t['initialize'] or t.get('tail_zero') or t.get('trim') and t['graph']=='bend')
            if not one('classified')['path']:before('classify','discard','return_53635','classified')
            else:before('classify','return_548af','classified')
        else:assert result==1
    if rows[-1]['op']!='step':
        assert rows[-1]['op'] in ('nearest','search','classify') and len(each('selector'))==1
        assert not each('release_main') and not each('entry')
        chosen=None
    else:
        chosen=idle if result in (None,1) else idle-16 if one('locomotion')['far'] else idle+16
        category=7 if chosen==idle else 1
        before('claim','selector','release_main','clear_string','clear_string','time','entry','step')
        expect(each('selector')[1],source=oldsource,request=chosen,requested=category,mode=4,force=0,
               caller_return=0x20065535,same=False,handle=holder)
        expect(one('release_main'),source=oldsource,request=chosen,handle=holder,mode=category,caller_return=0x20057192)
        assert len(each('vm_active'))==int(bool(holder))
        assert len(each('notify'))==len(each('unref'))==int(bool(holder and t['active']))
        if holder and t['active']:
            before('release_main','vm_active','notify','unref','clear_string')
            expect(one('notify'),handle=holder,caller_return=0x200570b3)
            expect(one('unref'),handle=holder,caller_return=0x200570c3)
        expect(each('clear_string')[0],handle=0,source=oldsource)
        expect(one('time'),time=24700,source=chosen,handle=0)
        expect(one('entry'),caller_return=0x200571df,source=chosen,handle=0)
        expect(one('step'),caller_return=0x200571ed,source=chosen,handle=newhandle,mode=category)
    return [t['label'],int(request),len(each('nearest')),len(each('build')),result,rows[-1]['path'],catalog.get(chosen),len(each('notify')),rows[-1]['op']]
count=Counter()
records={}
datasets={}
entries={}
for group,expected in [('CASES',30),('GRAPHS',12),('CHOICE',24),('INITIALIZED',16),('EDGES',56)]:
    path=w/(group+'.json')
    data=read(path)
    assert data['game']==h(raw) and data['input']==h(prior('ENTRY.json'))
    assert len(data['cases'])==expected
    datasets[group]=pin(path.read_bytes())
    summary=[]
    for t in data['cases']:
        assert (group,t['label']) not in entries
        entries[group,t['label']]=t
        try:summary.append(verify(t))
        except Exception:
            print(group,t['label'],flush=True)
            raise
        count.update(phases(t))
    records[group]=summary
assert len(entries)==138 and count['outer']==count['resume4']==count['think4']==138
assert count['dispatch']==276 and count['range']==410
assert count['path_request']==127 and count['nearest']==233 and count['build']==92
assert count['step']==126 and count['notify']==count['unref']==120
assert count['entry']==126 and count['search']==102 and count['free_record']==136
for key in ('direct','bend'):
    for flag in (0,1):
        for limit in (0,2048):
            for retained,until in [(0,24949),(1,0),(1,24949),(1,24950)]:
                t=entries['EDGES','%s-%d-%d-%d-%d'%(key,flag,limit,retained,until)]
                assert t['retained']==bool(retained) and hits(t,'build')[0]['expiry']==until
                assert hits(t,'classified')[0]['path']==(2 if key=='direct' else 3)
                assert catalog[t['trace'][-1]['source']]==('run' if limit==0 else 'walk')
    for support in ('native','unsupported'):
        for limit in (0,2048):
            t=entries['INITIALIZED','%s-%s-%d'%(support,key,limit)]
            assert any(q['fraction']!=1 for q in hits(t,'trace'))==(support=='native')
            assert catalog[t['trace'][-1]['source']]==('run' if limit==0 else 'walk')
for flag in (0,1):
    for kind in ('empty','blocked'):
        t=entries['EDGES','unrouted-%s-%d'%(kind,flag)]
        assert hits(t,'search') and not hits(t,'build') and t['trace'][-1]['source']==idle
    for goal in ('early','reverse'):
        t=entries['CASES',goal+'-'+str(flag)]
        assert bool(hits(t,'path_request'))==bool(1-flag)
    for mode in ('delay','occupied'):
        t=entries['CASES',mode+'-'+str(flag)]
        assert hits(t,'consider_path') and not hits(t,'path_request')
    for label in ('precleared','dead','unheld','inactive','other'):
        assert hits(entries['CASES',label+'-'+str(flag)],'step')
# Falsify one fact at a time in memory. All source traces stay read-only.
bad=0
for op,key,value in [('applied','range',0),('returned','value',0),('returned','operation',1),
 ('resume4','record',1),('think4','now',24800),('think4','request',idle),
 ('path_request','target',turn1),('path_request','flags',[0,1,1]),('nearest','position',turn1),
 ('nearest','cap',63),('search','solver_args',[1,0]),('build','chain',[0,1,2]),
 ('locomotion','far',0),('locomotion','until',24949),('classified','result',1),
 ('release_main','mode',7),('unref','handle',newhandle),('entry','handle',oldhandle),
 ('step','handle',0),('step','source',idle)]:
    temp=copy.deepcopy(entries['EDGES','direct-0-0-1-24949'])
    row=hits(temp,op)[0]
    assert row[key]!=value
    row[key]=value
    try:verify(temp)
    except (AssertionError,ValueError):bad+=1
    else:raise ValueError((op,key))
assert bad==20
out=dict(scope='Controlled GAME state and path selection ending at the initial step boundary. No map replay or VM execution.',
    columns=['case','path_requested','node_queries','builder','classifier','last_path_length','main_request','notify','end'],
    legend=dict(flag='Actor+78E',raw='Sentient+0C',close='Actor+78F',timer='Actor+748',budget='Actor+724',
        tail='Actor+6FE',far='3D distance versus Actor+754',last_path_length='Word at Actor+6F4 at the last observation'),
    results=records,events=dict(count),negative_checks=bad,scenarios=len(entries),private=datasets,
    catalog={hex(addr):name for addr,name in catalog.items() if name in ('stop','scripted','run','walk')},
    reference=dict(apply=0x200739a0,outer=0x2004e500,dispatch=0x2004e170,think9=0x20057640,resume4=0x20065310,
        think4=0x20065320,consider=0x20051f90,request=0x20052160,constructor=0x20052a00,
        solver=0x200636e0,builder=0x2005fa70,reset_deadline=0x2005fc3b,classifier=0x20053500,selector=0x200570d0),
    game_calls_only=True,actual_main_for_slot_178_known=False)
local=['source.py','cases.py','graph.py','graphs.py','choice.py','initialized.py','path_states.py','edges.py','review.py',
    'REVIEW.json','motion-m08/check.py','x08/check.py','x08/test_check.py','x08/inputs.json','verify.py','QUESTION.txt']
assert all(canonical(e/k)==canonical(w/k) for k in local)
b=dict(experiment='E0645',parent='e963a62e7d26b4f01dc5eddce5e6f1a79b096e7a',
    status='POST_POP9_REDISPATCH_AND_GOAL_TO_SOURCE_ORDER_ON_REFERENCE_GAME',candidate='E0643',
    previous_observation=pin(prior('ENTRY.json')),candidate_receipt=pin(prior('BUILD_INPUTS.json',641)),
    source=earlier['source']['after'],headers=earlier['source']['revision_headers'],candidate_game=keys,reference=pin(raw),
    tools=dict(emulator=unicorn.__version__,mode=32,loader=pin(canonical(ev/'iteration-0402/audit.py'))),
    inputs={k:pin(canonical(e/k))for k in local},order=pin(json_bytes(out)),abi=earlier['abi'],protocol=earlier['protocol'],
    compiled=False,live_attempt=False,src_changed=False,performance_measured=False)
seal('ORDER.json',out)
seal('BUILD_INPUTS.json',b)
print('Passed',len(entries),'traces',sum(count.values()),'events',bad,'mutations',b['order']['sha256'])
