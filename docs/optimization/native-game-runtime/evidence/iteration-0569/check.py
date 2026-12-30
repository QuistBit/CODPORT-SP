from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0569').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ACTOR_MODEL.json","inputs.py","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","life.c","roster.c","trigger.c","sample.h","session.c","field_group.inc","probe.cmd","plain.txt","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
runpy.run_path(str(where/'inputs.py'),run_name='verify')
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0571',parent='4e9fc11974c542295f554c4253636f39562c0def',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==3 and len(compiled)==1939
from collections import Counter
assert set(changes)=={'src/game/gsc_host/g_cod1_actor_model_read.inc','src/game/g_cod1_actor.h','src/game/gsc_host/g_cod1_actor_bootstrap_host.inc'}
assert len(read(w/'objects.json'))==54
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='3a3bbade4f53d49b52c7d6b2db478eb5a549f0d79c25dd08c2be9cea0e5dd46d'
ref=json.loads(scope['prior'](545,'ORIGINAL.json'))
for k in ('game','engine'):assert original[k]==ref[k]
assert original['maps']==33 and original['names']==149 and original['reads']==original['readonly']==600
assert original['count_transactions']==432 and original['dialogue']==2 and original['pairs']==1284
assert original['pathfinder_pairs']=={'info_vehicle_node':27,'trigger_multiple':10,'script_vehicle':5,'node_scripted':2}
import struct,itertools
blob=(w/'private.bin').read_bytes()
assert len(blob)==4+149*64+2*6*192+432*20 and pin(blob)['sha256']==original['private_data']
assert pin((w/'keys.bin').read_bytes())['sha256']==original['declarations']
names=[s[0].rstrip(b'\0').decode() for s in struct.iter_unpack('<64s',blob[4:4+149*64])]
assert len(set(names))==149 and names==sorted(names)
def compact(seq):return pin(json.dumps(list(seq),separators=(',',':')).encode())['sha256']
assert compact(itertools.product((0,144,318,941),[None,*names]))==original['classes']
counts=[]
for slot,prev,tag,raw,last in struct.iter_unpack('<IiIIi',blob[-20*432:]):
    v=struct.unpack('<f'if tag==4 else'<i',struct.pack('<I',raw))[0]
    assert tag in (4,5) and int(v)==last
    counts.append((slot,prev,tag,v,last))
assert compact(counts)==original['count_transcript']
assert text(w/'roster.c').split('int start_hooks')[1].strip()==scope['prior'](559,'roster.c').split('int start_hooks')[1].strip()
for k in ('sample.h','life.c'):
    assert scope['prior'](545,k).strip()==text(w/k).strip()
rows=ref['rows']
assert len(rows)==144
assert scope['prior'](557,'ORIGINAL.json').strip()==text(w/'ORIGINAL.json').strip()
assert scope['prior'](558,'session.c').strip()==text(w/'session.c').strip()
for name in ['trigger.c','sample.h','life.c']:
    assert scope['prior'](557,name).strip()==text(w/name).strip()
assert 'GscMapCountFieldHost():GscMapItemFieldHost()' in fixture['candidate']
assert fixture['candidate'].split('static int GscDeclarationItemSelect')[1]==fixture['base'].split('static int GscDeclarationItemSelect')[1]

radius=read(w/'RADIUS.json')
assert pin((w/'RADIUS.json').read_bytes())['sha256']=='a227c0b1dc5f9ad136b8e0022d11af300b4f230d04ea33db4bdc36f511c8a065'
assert radius['registered_actor']==43 and radius['registered_sentient']==9 and radius['field']==0x4005
assert radius['overrides']==199 and radius['placed']==18 and radius['spawn_points']==181 and radius['zero']==5 and not radius['pathfinder']
assert all(original[k]==radius[k] for k in ('maps','game','engine'))
radrows=list(struct.iter_unpack('<6I',(w/'radius.bin').read_bytes()))
assert len(radrows)==radius['transactions']==379 and compact(radrows)==radius['trace']['sha256']
assert sum(v[4]==0x7f800000 for v in radrows)==radius['overflow']==12
assert fixture['candidate']==fixture['base']

stats=read(w/'TEXT.json')
assert pin((w/'TEXT.json').read_bytes())['sha256']=='5c9c7ccffca1f6dd8279ae44f382c52dc6e4873695eadc9d866a0041bc2f5066'
assert stats['game']==original['game'] and stats['maps']==33 and stats['entities']==2117
assert stats['calls']==4234 and stats['sums']==[[172,40],[1678,413]]
wire=(w/'text.bin').read_bytes()
assert pin(wire)==stats['private']
samples=[(j,i,s,*[x.rstrip(b'\0').decode()or None for x in values]) for s,j,i,*values in struct.iter_unpack('<BBH4s24s',wire)]
assert compact(samples)==stats['pairs']['sha256']
tokens={t:i+1 for i,t in enumerate(sorted(set(x for row in samples for x in row[3:]if x is not None)))}
assert len(tokens)==stats['tokens']
assert compact((index,[tokens[x]] if x is not None else []) for r in samples for index,x in enumerate(r[3:],34))==stats['read']['sha256']
assert sum(t[2]for t in samples)==1918

source=read(w/'SPAWNERS.json')
assert pin((w/'SPAWNERS.json').read_bytes())['sha256']=='2be29549297e9e1bee949a92d371b2e3947cff01b36ab35af9574abb710dd48f'
data=(w/'spawners.bin').read_bytes()
assert pin(data)==source['private']
record_counts=[0]*33;value_counts=[0]*33
at=0;tags=Counter();declared=Counter();health_groups=Counter();pcount=0;identities=set()
while at<len(data):
    j,i,n,flags=struct.unpack_from('<IIII',data,at);at+=16
    assert 0<=j<33 and 0<n<=64 and flags&1 and (j,i) not in identities
    identities.add((j,i));record_counts[j]+=1
    row={};seen=set()
    for _ in range(n):
        k,v,t,bits=struct.unpack_from('<64s128sII',data,at);at+=200
        pcount+=1
        key=k.rstrip(b'\0').decode().lower()
        field=v.rstrip(b'\0').decode()
        row.setdefault(key,field)
        assert t in (0,1,4,5)
        if not t:continue
        assert key not in seen;seen.add(key)
        tags[str(t)]+=1;value_counts[j]+=1
        if j==12:
            declared[key]+=1
            if key=='script_health':
                assert t==5 and int(field)==bits
                health_groups[bits]+=1
    assert int(row['spawnflags'])==flags and row['classname'].startswith('actor_')
assert at==len(data) and sum(record_counts)==1918 and source['rows']==record_counts and sum(bool(k) for k in record_counts)==27
assert tags==source['types']=={'1':269,'4':348,'5':2270} and value_counts==source['published']
assert pcount==18459 and sum(value_counts)==2887 and record_counts[12]==92 and value_counts[12]==69
assert source['pathfinder']['keys']==declared and declared['script_health']==10
assert sorted(health_groups.values())==source['pathfinder']['health_group_sizes']==[1,2,2,2,3]
assert source['samples']['unknown']==134 and source['samples']['native']==15438

bias=read(w/'BIAS.json')
assert pin((w/'BIAS.json').read_bytes())['sha256']=='46147fa91b783517f6092e9dc2ee77ac385346499fa53bed1383d6f1bc4d33ef'
assert bias['field']==0x4001 and bias['offset']==0x28 and bias['game']==original['game'] and bias['engine']==original['engine']
assert len(bias['sources'])==6 and bias['literal_count']==25 and bias['transactions']==240
assert bias['sources']['maps/pathfinder.gsc']=='7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984'
wire=(w/'bias.bin').read_bytes()
assert pin(wire)['sha256']==bias['private']=='49b3f9012d25ce54189a04399e97ec95bc54fa30d2edaa2de6755eec035d93df'
observed=list(struct.iter_unpack('<5I',wire))
assert compact(observed)==bias['trace'] and len(observed)==240
assert {row[0]for row in observed}=={0,143,178,560,941}
for slot,index,tag,raw,final in observed:
    assert index==1 and tag in (4,5)
    number=struct.unpack('<i'if tag==5 else'<f',struct.pack('<I',raw))[0]
    assert -2147483648<=number<2147483648 and final==int(number)&0xffffffff
assert (0,1,5,(-150)&0xffffffff,(-150)&0xffffffff) in observed
birth=read(w/'BIRTH.json')
assert birth['game']==bias['game'] and birth['allocated']==36 and birth['team']==2
assert birth['threatbias']==0 and birth['scariness']==0x3f800000
assert birth['observations']==compact([i,2,0,0x3f800000]for i in range(36))
assert pin((w/'BIRTH.json').read_bytes())['sha256']=='0c5233e0b12066ee9b60a5ac8cb311d46b9d4d5df8ad09cf963bec59358e51ce'
pose=read(w/'POSE.json')
assert pin((w/'POSE.json').read_bytes())['sha256']=='b005606eb88f741f0f6b4400316aa636df8c97b054892e684e9f696dfdde913b'
assert all(pose[k]==original[k] for k in ('game','engine'))
assert pose['field']==0x802a and pose['offset']==0x178
assert pose['labels']==['stand','prone','crouch','Prone','PRONE','','x times 127']
assert len(set(pose['ids']))==8 and pose['ids'][0]==0
blob=(w/'pose.bin').read_bytes()
assert pin(blob)['sha256']==pose['rows']
poses=list(struct.iter_unpack('<7i',blob))
seq=list(itertools.product((-1,0,1),(-1,0,1),(-2147483648,-1,0,1,2147483647),(0,1,2),range(1,8)))
assert len(poses)==pose['checks']==945 and [t[:5]for t in poses]==seq
for a0,b0,c0,first,wanted,ok,last in poses:
    active=not a0 and b0!=0 and c0>=0
    assert ok==int((wanted==2)==active) and last==(wanted if ok else first)
assert sum(t[5] for t in poses)==pose['accepted']==720
assert sum(not t[3]for t in poses)==pose['undefined_before']==315
assert sum(not t[6]for t in poses)==pose['undefined_after']==75
assert sum(t[6]==6 for t in poses)==117
observed_model=read(w/'ACTOR_MODEL.json')
assert pin((w/'ACTOR_MODEL.json').read_bytes())['sha256']=='4bb4e6305a5997405eb25c4e44dd6bd5d2b7d4bcd53fb3707cd32d87281bf1d2'
assert observed_model['game']==original['game'] and observed_model['engine']==original['engine']
assert observed_model['field']==2 and observed_model['linked'] and observed_model['offset']==0x12d
assert observed_model['start']==31 and observed_model['count']==768
actor_table=[]
for slot in (143,536,941):
    for index in range(256):
        name='xmodel/Case%03d'%index if index else 'base-slot' if slot==536 else ''
        actor_table.append([slot,index,31+index,name])
assert [row for row in actor_table if row[1] in (0,1,127,128,255)]==observed_model['samples']
assert pin(json.dumps(actor_table,separators=(',',':')).encode())['sha256']==observed_model['transcript']

def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            elif entry==Path('tools/tests/xanim_commands_test.c').resolve():local['tools/tests/xanim_commands_test.c']=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local

for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==7,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','life.c','map.c','g_cod1_player_health_fields.inc','g_cod1_actor_model_read.inc','g_cod1_actor_model_registry.inc','g_cod1_actor_script_fields.inc','roster.c','sample.h','g_cod1_actor.h','g_cod1_actor_bootstrap_host.inc','gsc_fixture.c','gsc_session.c','g_client.c','g_spawn.c','g_cod1_entity_host.c','g_cod1_spawner_registry.inc','g_cod1_path_entity_registry.inc','g_cod1_spawner_count.inc','g_cod1_placed_actor_intake.inc','trigger.c','g_trigger.c','session.c','field_group.inc','g_cod1_entity_native_static.inc','gsc_session_map_item_actor_fields.inc','gsc_session_grenade_items.inc'}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()

    assert lines[-1]=='PASS registered=24'
    it=iter(lines[:-1]);totals=Counter()
    for backend in [0,1]:
        for f in range(11):
            assert next(it)=='test %d 2 1 0 %d'%(backend,f)
            if not f:assert next(it)=='birth bias=0 scariness_one=1 team=2'
            good=f in (0,9)
            answer='s00,p00,a,'+('anim,anim,live,declared,absent,captured,actormodel,unset,standing,seated,bias,default,floor,override,model,' if f==0 else '')+('gate,' if f in (0,4,5,6,7,10) else '')+('yes,done,' if good else '')
            assert next(it)=='%s %d %d %s'%('ok' if good else 'refused',backend,f,answer)
            snapshot=(33,1,33) if f in (0,10) else (19,1,-4) if f==9 else (33,0,-9999)
            assert next(it)=='snapshot %d %d %d %d'%((f,)+snapshot)
            totals['completed' if good else 'refused']+=1
            if f==9:assert next(it)=='connection %d retired=1 revival=0'%backend
            if f:continue
            assert next(it)=='actor model %d reads=768 validate=1530 drift=19 denied=32 buffers=4 legacy=1 script=2'%backend
            assert next(it)=='native %d classes=150 readonly=150 counts=432 guards=10 triggers=2 exact=2'%backend
            assert next(it)=='mixed %d previous=3 classified=3 reads=2 writes=1'%backend
            assert next(it)=='owners %d cases=432 denied=16 item_reads=2 item_writes=3 separate=4'%backend
            assert next(it)=='radius %d cases=379 authored=199 overflow=12 denied=16 aliases=6 script=3'%backend
            assert next(it)=='text %d rows=2117 export=1850 note=453 typed=1918 projections=2117 stale=2117 guards=30 intake=3'%backend
            assert next(it)=='bias %d cases=480 values=240 denied=34 aliases=12 script=2'%backend
            assert next(it)=='pose %d rows=945 accepted=720 unset=315 empty=117 invalid=15 protected=4'%backend
            assert next(it)=='model %d slots 256 script 2 drift 18 unsupported 17 alias 5 readonly 1 recycled 1'%backend
            for record in rows:
                v=[backend,record['slot'],record['field'],*record['before'],record['desired'],
                   int('error' not in record['events']),int('warn' in record['events']),*record['after']]
                actual=next(it)
                assert actual=='field '+' '.join(str(x) for x in v),(actual,v)
                totals['transactions']+=1
            assert next(it)=='guards %d 17'%backend
            totals['guards']+=17
            assert next(it)=='pose retirement %d cleared=1 retired=1'%backend
    for backend in [0,1]:
        assert next(it)=='test %d 2 1 0 0'%backend
        assert next(it)=='birth bias=0 scariness_one=1 team=2'
        assert next(it)=='sparse %d refused index=3'%backend
    assert next(it)=='sources maps=27 rows=1918 pairs=18459 fields=2887 strings=269 float=348 int=2270 pf=69 guards=7672'
    assert next(it,None)==None and totals==dict(completed=4,refused=18,transactions=288,guards=34)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==7 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=original['game'],maps=33,original_classes=600,original_transactions=432,source_pairs=1284,
    calls=24,totals=totals,sparse_control=2,models=512,classes=300,counts=864,invalid=20,dialogue=4,script_count_writes=2,
    composed_count_transactions=864,composed_denials=32,legacy_rejections=6,composed_reads=4,composed_writes=2,item_reads=4,item_writes=6,other_controls=8,
    radius_cases=758,radius_controls=44,radius_scripts=6,square_inf=24,overrides=199,registered_radius=0x4005,
    text_read=16936,text_retired=4234,text_guards=60,text_controlled_projection=4234,text_script_reads=8,
    declaration_source=source,source_rows=1918,source_values=2887,source_guards=7672,source_scripts=2,sparse_cow_groups=2,
    birth=birth,birth_checked=4,pose=pose,pose_comparisons=1890,pose_denied=450,pose_before_unset=630,pose_after_empty=234,pose_invalid=30,pose_private=8,pose_retirements=2,pose_session_writes=4,bias=bias,bias_values=960,bias_denials=68,bias_overlap=24,bias_connection_retirement=2,bias_script=4,
    actor_model_reads=1536,actor_model_script_reads=4,actor_model_original=observed_model,
    resource_validations=3060,actor_model_denials=64,actor_model_alias=8,actor_model_retirements=2,
    instrumented_tu=7,other_game_objects=54,
    risk='Controlled model resource replies, real field owners. The declaration corpus compares typed input and successful controlled class dispatch to commit. A separate small Session with three typed source fields checks use and mutation. The original class setter is stopped at the read-only entry and field arguments are observed before Add*. In the small Actor Session the test adapter temporarily selects the two exact composed providers during count access. The item registry and map lease are controlled, the spawner and Session dispatchers are real. Actual script actions on the live map require independent observation.',
    live_activation=False)
files={k.lower():v for k,v in compiled.items()}
source={'changed':{k.lower():v for k,v in changes.items()},
        'revision_headers':r['source']['revision_headers']}
r.update(targets={},inputs={},artifacts={})
r['inputs']['build_proposal_game.py']=pin((ev/'iteration-0101/build_proposal_game.py').read_bytes())
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
used=set()
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
pair=w.parent/'iteration-0548'
approved=read(ev/'iteration-0548/BUILD_INPUTS.json')
r['reused_targets']={}
for name in set(targets)-{'game'}:
    recorded=read(pair/(name+'-inputs.json'))
    assert aggregate(recorded)==approved['targets'][name]['revision_aware_inputs']
    for k,seal in recorded.items():
        assert pin((s/k).read_bytes())==seal,(name,k)
    r['reused_targets'][name]=approved['targets'][name]['revision_aware_inputs']
for name in ['game']:
    dest=w/'game-fields'
    obj=dest/'obj'/name
    root=dest/'obj/inputs'
    seen={}
    groups={}
    for i,group in enumerate(targets[name]['compile']):
        for a in group['sources']:
            assert a.lower() not in groups
            groups[a.lower()]=(i,group.get('headers'))
    for p in (obj/'dependencies').glob('*.json'):
        data=json.loads(p.read_bytes())['Data']
        key=Path(data['Source']).relative_to(root).as_posix().lower()
        i,h=groups.pop(key)
        headers={k.lower():v for k,v in sets.get(h,{}).items()}
        for entry in [data['Source'],*data['Includes']]:
            path=Path(entry)
            if not path.is_relative_to(root):continue
            local=path.relative_to(root).as_posix().lower()
            actual=headers.get(local,local)
            if local=='src/game/q_shared.h':assert (s/actual).read_bytes()==(s/local).read_bytes()
            if actual not in seen:
                digest=pin((s/actual).read_bytes())
                if all(local not in {x.lower() for x in hset.keys()} for hset in sets.values()):
                    assert pin(path.read_bytes())==digest
                seen[actual]=digest
            if actual in source['changed']:
                assert seen[actual]==source['changed'][actual]
                used.add(actual)
    assert not groups,groups
    if name in ('game','cgame'):assert 'src/game/bg_cod1_prone_pitch.h' in seen and 'src/game/bg_public.h' in seen
    if name=='wolf':assert 'src/client/cl_cod1_stance.h' in seen
    log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert set(source['changed'])==used,set(source['changed'])-used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
for binary in ('qagamex86.dll','cgamex86.dll','WolfSP.exe','uix86.dll'):
    src=w if binary=='qagamex86.dll' else pair
    r['artifacts'][binary]=pin((src/'game-fields/bin'/binary).read_bytes())
    if src==pair:assert r['artifacts'][binary]==approved['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=61
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_utils.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
