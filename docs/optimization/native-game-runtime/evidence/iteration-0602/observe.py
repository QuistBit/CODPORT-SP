"""Training route evidence. Compare observed positions, never synthesize
an unrecorded server command or assume that a client leaf is the server bank."""
from pathlib import Path
import runpy,json,math,sys,struct,hashlib,zipfile,re
where=Path('build/native-game-runtime/iteration-0602/owner-study/integration/approach')
proof=Path('docs/optimization/native-game-runtime/evidence')
def read(p):return json.loads(p.read_bytes())
def sig(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def prev(k,f):
    where=proof/f'iteration-{k:04d}'
    b=(where/f).read_bytes().replace(b'\r\n',b'\n')
    m=read(where/'MANIFEST.json')
    assert m.get('files',m)[f]==sig(b)
    return json.loads(b)
gamepins=prev(594,'BUILD_INPUTS.json')
oldgame=where.parents[2].parent/'iteration-0594'
pins=read(oldgame/'game-inputs.json')
assert sig(json.dumps(pins,sort_keys=True,separators=(',',':')).encode())==gamepins['targets']['game']['revision_aware_inputs']
tree=where.parents[2]/'candidate-src'
inputs=read(tree.parent/'game-inputs.json')
assert sig(json.dumps(inputs,sort_keys=True,separators=(',',':')).encode())==read(tree.parent/'BUILD_INPUTS.json')['targets']['game']['revision_aware_inputs']
expected=['src/game/cod1_gsc/move-delta-data.h','src/qcommon/cod1_actor_may_move14.h',
 'src/qcommon/cod1_actor_root14.h','src/qcommon/cod1_actor_root_interval14.h']
headers=read(where/'dep.json')['Data']
assert Path(headers['Source']).resolve()==(where/'delta.c').resolve()
real={Path(f).relative_to(tree.resolve()).as_posix().lower() for f in headers['Includes'] if Path(f).is_relative_to(tree.resolve())}
assert real==set(expected)
selected={}
def code(f):
 b=(tree/f).read_bytes()
 assert sig(b)==inputs[f]==pins[f],f
 assert b==(oldgame/'candidate-src'/f).read_bytes()
 selected[f]=sig(b)
 return b.decode('utf-8-sig')
for f in expected:code(f)
route=code('src/game/g_cod1_node_registry.inc')
motion=code('src/game/gsc_host/g_cod1_actor_motion.inc')
gate=code('src/game/gsc_host/g_cod1_actor_may_move.inc')
assert 'step==12' in route and 'return i+1;' in route
assert 'courseStep>=16 && courseStep<=18 && !m->notified' in motion
assert motion.count('scriptGoalReached=MotionWireGoalReached(')==1
assert 'self->rawGoal.position,self->defaults.goalradiusSquared,target' in gate
obs=Path('tools/tests/observe_retail_training_pose.py')
assert '"stance_mask": u32(a, 0x234)' in obs.read_text('utf-8-sig') and '"game_origin": vec(e, 0xe0)' in obs.read_text('utf-8-sig')
observer=sig(obs.read_bytes().replace(b'\r\n',b'\n'))
assets={}
def data(archive,name,sha):
    with zipfile.ZipFile(Path(sys.argv[3])/archive) as z:
        keys=[q for q in z.namelist()if q.lower()==name.lower()]
        assert len(keys)==1
        b=z.read(keys[0])
    assert sig(b)['sha256']==sha
    assets[name]=sig(b)
    return b
x=data('pak4.pk3','maps/training.bsp','578de844172916ab49949bb3ccadd67eeaf2589e7ce800d320116d22d0aca665')
assert x[:8]==b'IBSP;\0\0\0'
s=data('pak4.pk3','maps/training.gsc','bb86a2a21f3fa39c8e53ecc59d47c099095a719aa11e59c56d7f87eb24170315')
lines=['']+s.decode('cp1252').splitlines()
def contains(n,*parts):
 key=re.sub(r'\s+','',lines[n].lower())
 for word in parts:assert word.lower() in key,n
contains(1767,'goalradius','128')
contains(1794,'setgoalnode','nextnode')
contains(1795,'waittill','"goal"')
contains(1797,'nextnode.targetname','prone1','prone4')
contains(1798,'allowedstances','"prone"')
contains(1804,'getnode','nextnode.target')
contains(1810,'nextnode.script_delay')
lines=['']+data('pak5.pk3','animscripts/SetPoseMovement.gsc','bfbda770825e513c19be2d0cd5200bf70a9421e2ec70bd9c0fe40b593e78bb56').decode('cp1252').splitlines()
contains(1070,'crouchrun2prone_straight')
contains(1085,'getmovedelta','diveanim,0,1')
contains(1086,'localtoworldcoords')
contains(1087,'maymovetopoint')
contains(1088,'playtransitionanimation','diveanim')
contains(1091,'playtransitionanimation','crouch2prone_gunsupport')
clip=data('pak0.pk3','xanim/crouchrun2prone_straight','ad4a0c9f6a0cfa9df7f07ac142785876406d6b9a383e823fd4485109b04c8e3f')
n,o=struct.unpack_from('<ii',x,8+29*8)
t=x[o:o+n].rstrip(b'\0').decode('cp1252')
rows=[dict(re.findall(r'"([^"]+)"\s*"([^"]*)"',q))for q in re.findall(r'\{([^}]*)\}',t)]
def targets(k):
 return [(j,q)for j,q in enumerate(rows) if q.get("targetname")==k and q.get('classname','').startswith('node_')]

assert len(rows)==t.count('{')==t.count('}')==733
def point(row):return tuple(float(v)for v in row['origin'].split())
chains={}
for i,a in enumerate(rows):
 if a.get('targetname')!='runner':continue
 assert a['script_friendname'].startswith('Pvt. ')
 name=a['script_friendname'][5:]
 r=a
 seq=[]
 while r.get('target'):
    ((i,r),)=targets(r['target'])
    assert i not in seq
    seq.append(i)
 assert len(seq)==22 and name not in chains
 three=[rows[n]for n in seq[11:14]]
 assert three[1]['targetname']in ['prone'+str(k)for k in range(1,5)] and 'script_delay'not in three[2]
 xyz=[point(r)for r in three]
 assert [o[1] for o in xyz]==[-4655,-4799,-5007] and xyz[1][0]==xyz[2][0]
 chains[name]=xyz
from pathlib import Path
import gzip,json,hashlib,collections,itertools
arc=Path('docs/optimization/evidence/native-actor-runtime/stage-1')
old=Path('build/native-game-runtime/iteration-0336')
def iter_for(p):
    with (gzip.open(p,'rt',encoding='utf-8-sig') if p.suffix=='.gz' else p.open(encoding='utf-8-sig'))as f:
        for line in f:
            if line.strip():yield json.loads(line)
def pin(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[*sorted(arc.glob('stock-*-pose.jsonl.gz')),old/'continuous-wire.jsonl',old/'fresh-port-prone.jsonl']

keys={141:"Davis",220:"Lawrence",221:"Mantarro",222:"Murphy",223:"Elder",224:"Ambrose",225:"Cline"}
clips={'crouchrun2prone_straight','crouchrun2prone_left','crouchrun2prone_right','prone_crawl','prone_crawl2aim','prone_aim2crawl','crouch2prone_gunsupport','stand2prone_onehand','prone_shootfeet_straight45up','prone_shootfeet_straight45down'}
def bank(a):
 k=a.get('pose',{}).get('client_leaves')
 if k is None:k=(a.get('clock_only')or {}).get('client_leaves')
 return k
def stock(p):
 results=collections.defaultdict(list)
 for r in iter_for(p):
    for a in r.get('actors',[]):
        if a['name'] not in keys.values():continue
        results[a['name']].append((r['game_ms'],r['render_ms'],r['snap_ms'],a))
 return results

import subprocess,math,struct
def port(rows):
    a=Path('build/native-game-runtime/iteration-0602/owner-study/integration/approach')
    b=struct.pack('<I',len(clip))+clip+struct.pack('<I',len(rows))
    for goal,vec,r2 in rows:b+=struct.pack('<7f',*goal,*vec,r2)
    result=subprocess.run([str(a/'delta.exe')],input=b,stdout=subprocess.PIPE,timeout=12,check=True)
    records=result.stdout.decode('ascii').splitlines()
    assert len(records)==len(rows)+1 and records[0].startswith('delta ')
    delta=tuple(map(float,records[0].split()[1:]))
    values=[]
    for j,line in enumerate(records[1:]):
        name,num,v=line.split()
        assert name=='gate' and int(num)==j and v in ('0','1')
        values.append(int(v))
    return delta,values

assert len(chains)==7 and set(keys.values())==set(chains)
native=runpy.run_path(str(where/'edges.py'),run_name='verify')
give,proceed=native['notify_gate'],native['move_gate']
assert native['get'](0x2009a1f8)==native['bits'](6400)
original=prev(336,'PRONE_SEQUENCE.json')['original']
prior=prev(420,'LIVE.json')
retained=Path('build/native-campaign-runtime')/prior['trial']
for filename in ('profile/main/console.log','stderr.log'):assert pin(retained/filename)==prior['proof'][filename]
trace=(retained/'stderr.log').read_text('cp1252').splitlines()
log=(retained/'profile/main/console.log').read_text('cp1252').splitlines()
lookups=[]
def gate_at(goal,v):
 ok=proceed(goal,v)
 lookups.append((goal,v,128.**2,ok))
 return ok
controls=0
for px,py,pz in [(128,0,0),(0,128.001,0),(127.99,0,80),(0,0,80.001),(90,90,4),(91,91,0),
                 (0,0,-80),(0,0,-80.01),(100,-72,-40),(0,0,0)]:
    o=(px,py,pz)
    dst=(0,0,0)
    inside=px*px+py*py<=128**2 and abs(pz)<=80
    assert gate_at(dst,o)==inside
    for length,fee,turn in [(None,0,False),(250,6,False),(251,6,False),(257,0,False),(64,0,True),(120,0,False)]:
        expected=inside and not turn and (length is None or length+fee<=256.)
        assert give(o,dst,length=length,extra=fee,turn=turn)==expected
        controls+=1
delta,empty=port([])
magnitude=math.dist(delta,(0,0,0))
assert 109<magnitude<109.2 and not empty
port_tests=[]
for slot,name in sorted(keys.items()):
 a=prior['actors'][str(slot)]
 owner=str(slot)+'/'+str(a['generation'])
 q=[l for l in log if ' route] owner='+owner+' ' in l and ' arrived=1 notified=15 ' in l]
 assert len(q)==1 and q[0].startswith('['+name+' route]')
 reached=tuple(map(float,q[0].split('position=')[1].split(',')))
 host=int(q[0].split('tick=')[1].split()[0])
 assert reached[:2]==chains[name][1][:2]
 positions=chains[name]
 v=tuple(struct.unpack('!f',bytes.fromhex(t))[0] for t in a['movement_xyz_bits'])
 lines=[l.split()for l in trace if l.startswith('[E0422] move ') and l.split()[3]==str(slot)]
 assert len(lines)==1 and lines[0][9:]==a['movement_xyz_bits']
 assert lines[0][7:9]==['1087','1'] and int(lines[0][2])==a['start_vm_ms']
 assert gate_at(positions[2],v)
 port_tests.append(dict(slot=slot,elapsed_since_arrival_ms=a['start_vm_ms']+950-host,
    separation_to_next_xy=round(math.dist(positions[2][:2],v[:2]),5),port_move_result=1))
observations=[]
client_rows=[]
for p in files[1:3]:
    assert pin(p)==original[p.name]['compressed_sha256']
    sample=stock(p)
    assert set(sample)==set(chains)
    for name,v in sorted(sample.items()):
        r0,goal,future=chains[name]
        data=[z for z in v if -4995<=z[-1]['game_origin'][1]<=-4320]
        ((a,b),)=[(r,k)for r,k in zip(data,data[1:]) if r[-1]['stance_mask']!=k[-1]['stance_mask']]
        assert a[-1]['slot']==b[-1]['slot'] and a[-1]['stack']==b[-1]['stack']==[4]
        assert a[-1]['stance_mask']==2 and b[-1]['stance_mask']==4 and b[0]-a[0] in (50,100,150)
        u=a[-1]['game_origin'];o=b[-1]['game_origin']
        before=math.dist(goal[:2],u[:2])
        after=math.dist(goal[:2],o[:2])
        assert r0[1]>o[1]>goal[1] and after<=128.
        assert give(u,goal,length=before)==(before<=128.)
        assert give(o,goal,length=after)
        assert not give(o,goal,length=257)
        distance=math.dist(future[:2],o[:2])
        margin=distance-magnitude-128
        assert margin>80
        # The maximally favourable rotation towards the next horizontal goal.
        # The full 3D length deliberately overestimates possible XY progress.
        close=tuple(o[i]+(future[i]-o[i])*magnitude/distance for i in (0,1))+(o[2],)
        assert not gate_at(future,close)
        for degrees in range(0,360,5):
            phi=math.radians(degrees)
            point2=(o[0]+delta[0]*math.cos(phi)-delta[1]*math.sin(phi),
                o[1]+delta[0]*math.sin(phi)+delta[1]*math.cos(phi),o[2]+delta[2])
            assert not gate_at(future,point2)
        for t,render,snap,actor in data:
            active=[z for z in bank(actor)or [] if z[1]=='crouch2prone_gunsupport'and z[-1]>0]
            assert len(active)<=1
            if active:
                assert actor['game_origin'][1]>goal[1]
                client_rows.append(dict(trial=p.name,name=name,game_ms=t,render_ms=render,phase=active[0][2],weight=active[0][-1]))
        observations.append(dict(trial=p.name,name=name,slot=b[-1]['slot'],delta_ms=b[0]-a[0],first_new_mask_ms=b[0],
            last_old_mask_xy=round(before,5),first_new_mask_xy=round(after,5),next_clearance=round(margin,5)))
assert len(observations)==14 and sum(d['last_old_mask_xy']>128. for d in observations)==12
assert len(client_rows)==12
again,actual=port([a[:3]for a in lookups])
assert again==delta and actual==[int(a[3])for a in lookups]
assert len(lookups)==10+7+14*73 and controls==60
result=dict(boundaries=controls,additional_notifications=14*3,gates=len(lookups),gate_inside=sum(actual),
    game=native['sha'](native['game']),engine=native['sha'](native['image']),observer=observer,selected=selected,
    game_components=assets,original_234_change=observations,original_client_273_rows=client_rows,
    movement_length=round(magnitude,7),labeled_control='straight approach to node 13 with no enforced facing, then 14 assigned',
    old_port_endpoints=port_tests,unrecorded_original_calls_inferred=False,origin_held_for_angle_trials=True,
    complete_path_following=False,complete_original_move_call=False)
dest=where/'APPROACH.json'
payload=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
if not dest.exists() and __name__!='verify':dest.write_bytes(payload)
assert dest.read_bytes()==payload
print(controls,len(client_rows),len(lookups),sum(actual),sig(payload))
print([min(t[f]for t in observations)for f in ('last_old_mask_xy','first_new_mask_xy','next_clearance')])
print([max(t[f]for t in observations)for f in ('last_old_mask_xy','first_new_mask_xy','next_clearance')])
