from pathlib import Path
import hashlib,json,runpy,re
where=Path(__file__).parent
scope=runpy.run_path(str(where/'fixture.py'),run_name='verify')
w=scope['w'].resolve()
s=scope['s'].resolve()
h=scope['h'].resolve()
ev=scope['ev']
pin=scope['pin']
prior=scope['prior']
text=scope['text']
def read(p):return json.loads(p.read_bytes())
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
def aggregate(d):return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","fixture.py","controller.h","probe.c","probe.cmd","plain.txt","check.py"]:
    assert text(w/name)==text(where/name)
base=json.loads(prior(499,'BUILD_INPUTS.json'))
source={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(source)==1936 and aggregate(source)==base['source']['after']
active=aggregate(source)
r=dict(experiment='E0502',parent='4772536d4b0029bc01d596ac3255a4b61b5f3cef',source=dict(before=active,after=active,changes={}),
       components={},reuse='E0501 CGAME / E0498 GAME',abi=base['abi'],protocol=base['protocol'],artifacts=base['artifacts'])
for path in ('iteration-0499/final/bin/cgamex86.dll','iteration-0496/game-fields/bin/qagamex86.dll'):
    assert pin((w.parent/path).read_bytes())==r['artifacts'][Path(path).name]
frame=ev/'iteration-0357/RETAIL_DOBJ_FRAME_GENERATION.json'
receipt=pin(frame.read_bytes().replace(b'\r\n',b'\n'))
assert receipt==read(frame.parent/'MANIFEST.json')[frame.name]
ref=read(w/'REFERENCE.json')
e=read(frame)
assert ref['engine']==e['original_engine_sha256']
assert ref['ops']==[17,24,19] and ref['kinds']==[11,13]
assert ref['game']==json.loads(prior(475,'REFERENCE.json'))['game']
assert len(ref['cases'])==12 and len(ref['samples'])==78 and len(ref['denied'])==2
assert [(x['copies'],x['pose_bytes']) for x in ref['work']]==[(96,2304),(94,2256),(94,2256)]
def exports(index):return [e.get('export','send') for e in read(frame)['sequence'][index]['events']]
assert exports(1)==exports(2)==[11] and exports(4)==[22,11,24,'send']
assert exports(-2)==[10,22,11,10,11,10,11,24,'send']
r['timing']=dict(E0359=receipt,partial=exports(1),full=exports(4),catchup=exports(-2))
assert ref['pair']['calls']==[24,17,17] and ref['pair']['first']['output']!=ref['pair']['later']
assert ref['pair']['first']['cells']==json.loads(prior(472,'REFERENCE.json'))['cases'][0]['after']['cells']
for x in ref['samples']+ref['denied']:
    assert x['calls']==[24,17] and x['services'] in [[162,223],[162,223,174,159],[162,223,174,159,158]]
    assert x['after'][0]==x['cells'][0] and x['after'][3:]==x['cells'][3:]
    if 158 in x['services']:assert x['output'][4:7]==[0,0,0]
assert sum(x['cells']!=x['after'] for x in ref['samples'])==12
assert sum(x['kind']==11 for x in ref['samples'])==38
r['reference']={k:ref[k] for k in ('game','engine','cgame','ops','kinds','controls','work')}
r['sources']={}
for key,a,z in [('game/g_main.c',439,446),('server/sv_main.c',880,904),
 ('game/gsc_host/g_cod1_actor_generic_host.inc',83,104),('game/gsc_host/g_cod1_actor_xanim.inc',176,191),
 ('game/gsc_host/g_cod1_actor_face_frame.inc',362,383),('game/gsc_host/g_cod1_entity_host.c',1739,1799),
 ('game/gsc_host/g_cod1_entity_host.c',1868,1915),('game/gsc_host/g_cod1_actor_source_pose.inc',14,34),
 ('game/gsc_host/g_cod1_actor_unmounted_publisher.inc',150,175),('game/gsc_host/g_cod1_shared_dobj.inc',68,152),
 ('game/gsc_host/g_cod1_shared_mg_body.inc',1,12),('cgame/cg_cod1_shared_pose.inc',172,189),
 ('cgame/cg_cod1_source_pose.inc',1,32),('qcommon/cod1_actor_prone_pose_apply14.h',1,22),
 ('game/gsc_host/g_cod1_actor_registry.inc',1,171)]:
    path=s/'src'/key
    data=path.read_bytes().splitlines(keepends=True)
    assert z<=len(data),(key,z,len(data))
    r['sources'][key+":"+str(a)]=[a,z,pin(b''.join(data[a-1:z]))]
r['generated']={f:pin((w/f).read_bytes()) for f in ['probe.c','probe.cmd','registry.inc','controller.h','vectors.txt']}
for name in ('plain','asan'):
    folder=w/name
    d=read(folder/'deps/probe.c.json')['Data']
    local={}
    for f in [d['Source']]+d['Includes']:
        p=Path(f).resolve()
        if p.is_relative_to(s):
            k=p.relative_to(s).as_posix()
            assert pin(p.read_bytes())==source[k]
        elif p.is_relative_to(w):
            k=p.relative_to(w).as_posix()
            assert pin(p.read_bytes())==r['generated'][k]
        else:
            assert 'microsoft visual studio' in f.lower() or 'windows kits' in f.lower(),f
            continue
        local[k]=pin(p.read_bytes())
    assert {Path(k).name for k in local}>={'probe.c','controller.h','registry.inc','g_cod1_actor_prone_pose.inc',
        'bg_cod1_active_prone14.h','cod1_actor_source_pose14.h','cod1_actor_prone_controller14.h'}
    log=(folder/'compile.log').read_bytes()
    assert not re.search(rb'warning |error |LNK',log)
    output=(w/(name+'.txt')).read_bytes()
    rows=output.decode().splitlines()
    assert rows.pop()=='PASS 81 writes=72 skips=7 refused=2 changed=12 ordinary=22 support=50 incompatible=17'
    samples=scope['rows']
    assert len(rows)==72 and [int(v.split()[1]) for v in rows]==[j for j,x in enumerate(samples) if 158 in x['services']]
    for line in rows:
        _,j,support,fits,ordinary=line.split()
        x=samples[int(j)]
        assert int(support)==int(bool(x['cells'][0]))==1-int(ordinary)
        assert int(fits)==int(not (x['output'][0] or x['output'][2]))
    inputs=aggregate(local)
    write(w/(name+'-inputs.json'),local)
    r['components'][name]=dict(inputs=inputs,count=len(local),warnings=0,compile=pin(log),output=pin(output),
                               binary=pin((folder/'test.exe').read_bytes()))
    print(name,len(local))
for k in ('inputs','output'):assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(transfer_cases=12,controller_cases=81,sampled=72,ordinary=22,support=50,
                   rejected_by_existing_validator=17,skips=7,claim_refused=2,client_timer_mutations=12,
                   controlled_models=True,body_provider_activated=False,live_render=False)
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])
