"""Verify the sealed point SERVER component build and the exact local comparison report."""
from pathlib import Path
import runpy,struct,hashlib,re,json,sys
where=Path(__file__).resolve().parent
repo=Path.cwd()
ev=repo/'docs/optimization/native-game-runtime/evidence'
w=repo/'build/native-game-runtime/iteration-0623'
prev=w.parent/'iteration-0622'

def seal(b):
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def aggregate(d):
    return seal(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def read(p):
    return json.loads(p.read_bytes())
def sealed(n,f):
    p=ev/f'iteration-{n:04d}'/f
    b=p.read_bytes().replace(b'\r\n',b'\n')
    m=read(p.parent/'MANIFEST.json')
    assert seal(b)==m.get('files',m)[f]
    return b
def canon(p):
    return p.read_text('utf-8-sig').rstrip().encode()+b'\n'
names=["prepare.py","edits.json","cm_cod1_point_sight.h","sv_cod1_point_sight.inc","source.json","fixture.py","inputs.json","server.c","cm.c","server.cmd","original.py","verify.py","compare.cmd","SERVER.json","production.py","production.cmd","VIEWS.json","native_test.py","native-test.log","check.py"]
for n in names:assert canon(w/n)==canon(where/n),n
p=runpy.run_path(str(where/'prepare.py'),run_name='verify')
fx=runpy.run_path(str(where/'fixture.py'),run_name='verify')
prod=runpy.run_path(str(where/'production.py'),run_name='verify')
parent=json.loads(sealed(622,'BUILD_INPUTS.json'))
assert parent['experiment']=='E0624'
src=read(w/'source.json')
assert src['before']==parent['source']['after'] and len(src['changes'])==7
assert src['after']['sha256']=='1c7c45322b5e10817edac99a66195e1457f64f46287b77ccea727c98598ce8da'
assert len(p['after'])==1988 and src['revision_headers']==parent['source']['revision_headers']
assert parent['abi']==[85,61] and parent['protocol']==61
assert parent['original_engine']==seal(Path(sys.argv[1]).read_bytes())
assert seal(canon(w/'SERVER.json'))['sha256']=='0808691e3fc611c6c32fa17462b3eceb3620efe0e620701f471de646ae20d4b5'
data=read(w/'SERVER.json')
baseline=json.loads(sealed(622,'WORLD.json'))['world']
expected={'fixture':(2671,409,2259,3,3,39,71),'pathfinder':(4368,3184,1184,0,182,0,4368),
          'burnville':(10248,9573,675,0,427,0,10248)}
log=[]
for k,(n,entity,clear,world,models,known,sequences) in expected.items():
    u=data['server'][k]
    assert n==u['queries']==sum(u['cases'].values())==u['visits']['world']
    assert u['outcomes'].get('world',0)==world
    assert u['outcomes']['entity']==entity and u['outcomes']['clear']==clear
    assert u['fixed_sequences']==sequences and u['fixed_results']==known
    assert u['original']==u['candidate'] and u['visits']['transformed']==u['visits']['model']
    assert u['map_sha256']==baseline[k]['map_sha256']
    if k=='fixture':
        assert u['models']==models==3 and u['visits']['capsule']==u['visits']['box']==1813
        assert u['visits']['swap']==1813 and u['visits']['inline']==32 and u['visits']['candidate']==7201
    else:
        assert n==models*24==u['models']*24==u['visits']['inline']
        assert u['geometry']==baseline[k]['geometry']
        assert seal((w.parent/'iteration-0344'/(k+'.bsp')).read_bytes())['sha256']==u['map_sha256']
    old=data['world'][k]
    assert old['results']==baseline[k]['original'] and old['regression']==baseline[k]['regression']
    log.append(f"PASS {k} {n} {old['cases']} {old['regression'].get('pairs',0)}")
assert log==canon(w/'native-test.log').decode().splitlines()
views=read(w/'VIEWS.json')
assert {k:len(u) for k,u in views.items()}=={'541A':131,'118C':5,'413C':4}
official=json.loads(sealed(605,'BUILD_INPUTS.json'))
for f in ('tools/windows-headers.json','tools/windows-x86.json'):
    assert seal((w/'candidate-src'/f).read_bytes())==official['inputs'][f]

def build(k):
    root=w/k
    sources={}
    dependencies={}
    for p in (root/'deps').glob('*.json'):
        info=read(p)['Data']
        source=Path(info['Source']).name.lower()
        assert source not in dependencies
        dependencies[source]=[]
        for name in [info['Source']]+info['Includes']:
            f=Path(name).resolve()
            if not f.is_relative_to(w):
                assert 'windows kits' in name.lower() or 'microsoft visual studio' in name.lower(),name
                continue
            key=f.relative_to(w).as_posix().lower()
            h=seal(f.read_bytes())
            assert sources.setdefault(key,h)==h
            dependencies[source].append(key)
            if '/' not in key:
                assert key in ('entry.inc','owner.inc','server.c','cm.c','geometry.inc')
            elif k!='native':
                assert key.startswith('candidate-src/src/')
            else:
                folder,tag,path=key.split('/',2)
                assert folder==k
                info2=views[tag.upper()][path]
                assert h=={p:info2[p] for p in ('sha256','bytes')}
    assert len(dependencies)==10
    assert len(sources)==(145 if k=='native' else 142)
    for f in ('sv_world.c','server.c'):
        assert any(p.endswith('/sv_cod1_point_sight.inc') for p in dependencies[f])
    for f in ('cm_v59.c','cm.c'):
        assert any(p.endswith('/cm_cod1_point_sight.h') for p in dependencies[f])
    assert any(p.endswith('/v59_point_sight.h')for p in dependencies['v59_query.c'])
    if k!='native':
        for name,h in src['changes'].items():assert sources['candidate-src/'+name]==h
    else:
        assert 'native/541a/src/server/server.h' in dependencies['sv_world.c']
        assert 'native/413c/src/qcommon/v59/v59_collision.h' in dependencies['v59_narrow.c']
    logs=b'\n'.join(p.read_bytes() for p in root.glob('*.log'))
    warn=sorted(re.findall(rb'warning (C\d+)',logs))
    assert warn==[b'C4090']+[b'C4101']*7+[b'C4244']
    for ln in logs.splitlines():
        if b'warning ' in ln:assert b'v59_load.c' in ln or b'cod1_actor_clock_ranges46.h' in ln
    binary=(root/'test.exe').read_bytes()
    pe=struct.unpack_from('<I',binary,60)[0]
    assert binary[pe:pe+6]==b'PE\0\0L\x01'
    assert (b'clang_rt.asan' in binary.lower())==(k=='asan')
    return dict(test=seal(binary),inputs=aggregate(sources),local_files=len(sources),
                units=len(dependencies),dependencies=aggregate(dependencies),warnings={'C4090':1,'C4101':7,'C4244':1})
builds={k:build(k)for k in ('plain','asan','native')}
for key in ('inputs','dependencies','local_files'):assert builds['plain'][key]==builds['asan'][key]
result={'experiment':'E0625','base':'E0624','live_origin':'E0623','source':src,
        'components':builds,'original_engine':parent['original_engine'],
        'abi':parent['abi'],'protocol':parent['protocol'],'abi_basis':'E0622 inherited, no module link',
        'inputs':{k:seal(canon(w/k))for k in names},
        'observed':dict(report=seal(canon(w/'SERVER.json')),server_queries=17287,point_world=38093,
                        volume_pairs=9230,inline_models=609,negative_controls=30,game_integrated=False)}
b=(json.dumps(result,indent=2,sort_keys=True)+'\n').encode()
out=where/'BUILD_INPUTS.json'
if out.exists():assert canon(out)==b
else:out.write_bytes(b)
print('PASS',seal(b))
