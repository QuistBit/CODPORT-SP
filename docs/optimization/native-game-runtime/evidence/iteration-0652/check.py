from pathlib import Path
import sys,runpy,re,json,hashlib,zipfile
from collections import Counter
w=Path("build/native-game-runtime/iteration-0652").resolve()
e=Path(__file__).parent.resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
def text(p):return p.read_text('utf-8-sig')
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def write(n,d):
    blob=(json.dumps(d,indent=2,sort_keys=True)+'\n').encode()
    if not (w/n).exists() and e==w:(w/n).write_bytes(blob)
    assert (w/n).read_bytes()==blob,n
    if e!=w:assert text(e/n).strip()==text(w/n).strip(),n
def check(n):return runpy.run_path(str(e/n),run_name='verify')
assert sys.flags.optimize==0
base=check("prepare.py")
assert len(base['before'])==1999 and base['aggregate'](base['after'])['sha256']=='6ab43da9a6dfb83623c702e60df03f231aac1ab1fb216df53b860e1c34693ee3'
build=check("finish.py")
g=build['g'];game=build['record'];before=g['record']
assert game==read(w/'POSE_GAME.json')
assert game['artifacts']['qagamex86.dll']['sha256']=='6c3a2ae784e20bf40a4f6e772e5fda69ff6c0c4c47ad95dc7a6dcd7bd350036b'
assert game['source']['after']['sha256']=='8ada2bd6ea09dcffc0b5b733c68814fe219dd98aa215ea1c48cc2012dc804452'
assert game['host_inputs']==453 and game['local_inputs']==1117
assert len(game['consumers'])==3 and len(game['source']['changes'])==5
assert game['tests']==before['tests'] and before['linked_old_objects']==57 and game['linked_old_objects']==59
assert all(v==build['reused'][k] for k,v in before['rebuilt'].items() if k!='g_cod1_entity_host.obj')
assert sum(before['compiled_warnings'].values())==2078 and len(before['redirects'])==5
assert game['protocol']==before['protocol'] and game['abi']==before['abi']
assert 'GAME=86 CGAME=61' in text(w/'POSE_ABI_PAIR.txt')
assert 'PASS configured GAME ABI=86' in text(w/'POSE_ABI_GAME.txt')
stand=check("stand.py")
check("inspect.py")
check("pose-test.py")
assert set(stand['modes'])=={'plain','asan'}
assert len(stand['objects'])==54
for k in stand['modes'].values():assert k['inputs']==135 and len(k['objects'])==11
assert pin(text(w/'pose.c').replace('pose-src/src/game/gsc_host/','gsc_host/').encode())!=pin(text(w/'probe.c').encode())
sparse=text(w/'inspect.txt')
assert sparse.count('leaves=0 packet=1 nodes=2 clips=0 model=1 bones=73 head=32')==2
for i,ch in [(0,6),(4,2)]:
    line=f'branch ordinal={i} parent=0 children={ch} live=1 weight=3f800000 goal=3f800000 phase=00000000 reachable=1'
    assert sparse.count(line+'\n')==2
assert sparse.count('visit=0 owner=1 answer=0 reads=2 fog=0 calls=0')==sparse.count('native6A2B0 head: observer=144')==2
assert 'PASS 2 first\ndriver exit 0' in sparse
assert [int(k)for k in re.findall('initial id=0 now=(\\d+)',sparse)]==[17100,1200]
assert 'native6A2B0 head:' in text(w/'plain.txt') and 'driver exit 0' not in text(w/'plain.txt')
def validate(data):
    lines=data.splitlines()
    assert not any(s in data for s in ('Assertion','AddressSanitizer','runtime error','Traceback'))
    assert lines[-3:]==['PASS 128 first','driver exit 0','step coverage 1 268']
    cases=data.split('example id=')
    assert len(cases)==129 and not cases[0]
    totals=Counter()
    for pos,segment in enumerate(cases[1:]):
        n,vm=divmod(pos,2)
        variant=5 if (n+vm)%2 else 7
        case=([0,0,1,3,4,5,7,8,12,9][n] if n<10 else int(54<=n<=57 or n>=60))
        assert segment.startswith(f'{n} vm={vm} wide={(vm+n//2)&1} variant={variant} point={case}\n')
        rows=segment.splitlines()
        def one(prefix):
            group=[s for s in rows if s.startswith(prefix)]
            assert len(group)==1,(n,vm,prefix)
            return group[0]
        def exact(s):assert one(s.split(' ',1)[0]+' ')==s,(n,vm,s)
        now=1200 if variant==5 else 17100
        wide=(vm+n//2)&1
        exact(f'placed wide={wide} variant={variant} model=1 now={now-50} low=4162 block={1 if wide else 256} ok=1 returns=1 frames=2 drift=0')
        exact(f'vm={vm} case=2 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=1 state=3 reason=')
        exact('map placed=1 wide=%d ordinal=0 tick=1 delta=50 command=0 actual=4 future=4 ready=0 faceDelta=50 revisions=2 paused=1'%((vm+n//2)&1))
        exact(f'initial id={n} now={now} live=2 count=2078 a=1 state=4,4 target=1 entered=1 f=1')
        ok=int(n<10)
        reads=1 if 10<=n<50 else 2
        fog=0 if reads==1 or case==12 else 1 if n in [50,51,58] or case and not ok else 2
        point=int(bool(case))
        raw=-2147483648 if n==60 or not point else 2 if case in (3,5,9) else -1 if case==4 else 0
        prefix=f'visit={n} owner=1 answer={ok} reads={reads} fog={fog} calls={point} hit={raw} changed={int(10<=n<=57)} reason='
        what='head' if reads==1 else 'ENGINE point sight query refused' if point else 'fog' if fog==1 else 'changed owner'
        why='' if ok else f'spawn native6A2B0 {what}: observer=144 target=0 index=1 now={now}'
        assert one('visit=')==prefix+why,(n,vm,one('visit='),prefix+why)
        rc=int(n not in (16,17,22,28,35,36,37,38,52))
        exact(f'complete id={n} rc={rc} cursor={int(rc or n==37)} reads={reads} fog={fog} point={point} closed=1 resource={reads-1} answer={ok} unchanged=1')
        exact('sight-trial=-1 current=144 boxes=0 masks=0')
        exact('observed links=0 position=0 angles=0 unchanged=0')
        exact('world links=0 position=0 angles=0 stale=0 outside=0 bounds=1 sectors=0 lost=0')
        assert 'installed=4 look=1 reviews=1 expired=2 rejected=4 live=2' in one('end wide=')
        assert segment.count('compare tree=')==segment.count('project id=')==ok
        totals.update(dict(visits=1,returned=ok,refused=1-ok,unmodified=1,stale_frame=1-rc,reads=reads,full=reads-1,ray_attempts=point))
        if not ok:
            totals[what]+=1
            continue
        visible=int(n in (2,6,7,8,9))
        exact('compare tree=2 retained=2 leaves=0 missing=0 bones=73 slot=32')
        exact(f'project id={n} t={now} point={case} ray={point} raw={raw} previous={4660 if n==9 else 0} visible={visible} queries={0 if point else 4294967295} stamp={now} chosen={visible} score={3477 if visible else -2147483647} origin=c3022fae,41c00029,429d5d0e heading=3f800000,38802baa,00000000')
        totals.update(dict(in_range=point,chosen=visible,clear=int(raw==0),threshold_zero=int(n==9),filtered=1-point))
    return dict(totals)
sample=text(w/'sample.txt')
safe=text(w/'safe.txt')
summary=validate(sample)
assert validate(safe)==summary and sample==safe
assert summary['returned']==20 and summary['refused']==108 and summary['chosen']==10
assert summary['reads']==176 and summary['full']==48 and summary['ray_attempts']==32
def reject(a,b):
    assert a in sample and a!=b
    try:validate(sample.replace(a,b,1))
    except AssertionError:return True
    raise AssertionError((a,b))
mutations=[
 ('owner=1','owner=0'),('live=2','live=1'),('f=1\n','f=2\n'),('reads=2','reads=1'),('ready=0','ready=1'),
 ('actual=4','actual=9'),('query refused','query accepted'),('changed owner','no owner'),('rc=0 cursor=0','rc=1 cursor=0'),
 ('state=4,4','state=9,4'),('entered=1','entered=0'),('target=1','target=0'),('vm=1 wide=','vm=0 wide='),
 ('stamp=1200','stamp=1199'),('stamp=17100','stamp=0'),('previous=4660','previous=0'),('raw=-1 ','raw=0 '),
 ('visible=1','visible=0'),('chosen=0','chosen=1'),('score=3477','score=3478'),('queries=4294967295','queries=0'),
 ('heading=3f800000','heading=3f800001'),('origin=c3022fae','origin=c3022faf'),('closed=1','closed=0'),
 ('unchanged=1','unchanged=0'),('resource=0','resource=1'),('slot=32','slot=0'),('leaves=0','leaves=1'),
 ('bones=73','bones=74'),('model=1 now=','model=0 now='),('returns=1 frames=2','returns=1 frames=1'),('PASS 128','PASS 127'),
 ('driver exit 0','driver exit 1'),('step coverage 1','step coverage 0')]
assert all(reject(a,b) for a,b in mutations)
vfs=read(w/'sample-clips.json')
assert vfs==read(w/'safe-clips.json')
prior=read(w/'inspect-clips.json')
for k in ('reads','unique','bytes','sequence','models','step','unchanged'):assert vfs[k]==prior[k]
assert len(vfs['models'])==2 and vfs['model_reads']==[1 if 10<=k//2<50 else 2 for k in range(128)]
assert vfs['cases']==128 and vfs['reads']==vfs['unique']==269
assert vfs['sequence_per_run']==[vfs['sequence']]*128
assert vfs['sequence']=='9db18a2de65e9f0bab4e392609977a36a6e19dbe77b16236a738272582354a1d'
assert vfs['unchanged']['sequence']=='c3e101b2d5d19dd79b199e3d23283f10fec6a0e91f3d6d65449b80a34ece4f3b'
resources={}
for path in sorted(Path(sys.argv[1]).glob('pak*.pk3')):
    with zipfile.ZipFile(path) as z:
        for obj in z.infolist():
            k=obj.filename.lower().replace('\\','/')
            if k.startswith(('xmodel/','xmodelparts/')):
                sig=pin(k.encode())['sha256']
                if any(r[0]==sig for r in vfs['models']):
                    resources[sig]=[sig,path.name,obj.file_size,pin(z.read(obj))['sha256']]
assert len(resources)==2 and all(resources[r[0]]==r for r in vfs['models'])
assert [r[2] for r in vfs['models']]==[999,4342]
assert seal(w/'sample.txt')==seal(w/'safe.txt')
parts={};measured={};units={}
for name,expected in [('plain',['probe','life','map']),('inspect',['inspect']),('sample',['pose']),('safe',['pose','life','map'])]:
    root=w/name
    files=list((root/'deps').glob('*.json'))
    assert {q.name for q in files}=={k+'.c.json' for k in expected}
    data={}
    for file in files:
        d=read(file)['Data']
        source=Path(d['Source']).resolve()
        local={}
        for path in [d['Source']]+d['Includes']:
            f=Path(path).resolve()
            if f.is_relative_to(w):
                key=f.relative_to(w).as_posix().lower()
                sig=seal(f)
                if '/' in key:
                    scope,part=key.split('/',1)
                    if scope=='header-609a':
                        assert part in g['material'] and sig==g['updated'][g['material'][part]]
                    elif scope=='pose-src':
                        assert sig==build['updated'][part] and part in build['names']
                    else:
                        assert scope=='candidate-src'
                        assert sig==g['updated'].get(part,read(w/'wolf-inputs.json').get(part)),part
                        if name in ('sample','safe'):assert part!=build['key']
                local[key]=sig
            else:assert any(t in path.lower()for t in ('microsoft visual studio','windows kits'))
        if source.name=='pose.c':
            used={k.split('/',1)[1]for k in local if k.startswith('pose-src/')}
            assert used==build['names'] and len(used)==453
        data.update(local)
        if source.name in units:assert units[source.name]==local
        units[source.name]=local
    parts[name]=data
    raw=(root/'compile.log').read_bytes()
    warnings=dict(Counter(re.findall(r'warning (C\d+)',raw.decode('ascii','ignore'))))
    count=dict(C4102=2070,C4101=2,C4090=2,C4005=1,C5287=1,C4405=1)
    if name=='safe':
        count.update(C4731=2,C5073=2)
        assert all(b'C1AL14_Operation' in line for line in raw.splitlines() if b'C5073' in line or b'C4731' in line)
    assert count==warnings and sum(count.values())==raw.count(b'warning C')
    assert all(t not in raw for t in (b'error C',b'warning LNK',b'error LNK',b'error D'))
    objects={p.name:seal(p) for p in root.glob('*.obj')}
    assert set(objects)=={k+'.obj' for k in expected}
    measured[name]=dict(inputs=aggregate(data),count=len(data),objects=objects,binary=seal(root/'test.exe'),warnings=warnings,compile=pin(raw))
assert parts['safe']=={**parts['sample'],**units['map.c'],**units['life.c']}
assert [len(parts[k])for k in ('plain','inspect','sample','safe')]==[519,468,475,537]
assert {k:seal(w/'plain'/k)for k in ('map.obj','life.obj')}.items()<=measured['plain']['objects'].items()
assert 'plain\\map.obj pose.c plain\\life.obj' in text(w/'pose.cmd')
write('component-inputs.json',parts['safe'])
recovery={}
for op,code in [('game',1),('game-abi',1),('game-abi-complete',0),('plain-build',0),('plain-test',1),('measure-empty',0),('pose-game',0),('sample-build',0),('sample-test',0),('safe-build',0),('safe-test',0)]:
    path=w/'recovery'/op
    meta=read(path/'result.json')
    assert meta['exit_code']==code and meta['status']==('failed'if code else 'completed')
    for section in ('inputs','outputs'):
        data=path/(section+'.json')
        assert seal(data)['sha256']==meta[section]['sha256']
    recovery[op]=dict(code=code,sha256=seal(path/'stdout-stderr.log')['sha256'])
preserved=read(w/'recovery/game/outputs.json')
assert sum(v is not None for v in preserved.values())==61
for k,v in preserved.items():
    if v:assert seal(Path(k))==v
assert 'preserved through LINK 61' in text(w/'recovery/game-abi-complete/stdout-stderr.log')
record=dict(experiment='E0654',base='E0648',source=game['source'],game=game,game_inputs=game['revision_aware_inputs'],
    abi=game['abi'],protocol=game['protocol'],artifacts=game['artifacts'],components=measured,
    observed=dict(per_mode=summary,rejected_mutations=len(mutations),output=pin(sample.encode()),support=seal(w/'support.json'),
        sequence=vfs['sequence'],models=vfs['models'],source_nodes=[0,4],comparisons=20),
    intermediate=dict(source=before['source']['after'],game=before['artifacts']['qagamex86.dll'],steps=before['compiled'],
        retained_objects=before['linked_old_objects'],warning_count=sum(before['compiled_warnings'].values()),recovery=recovery,
        before_head_failure=pin(sparse.encode()),preserved_after_link=61))
write('BUILD_INPUTS.json',record)
print('E0654 verified',summary,len(mutations),len(parts['safe']),record['observed']['output'])
