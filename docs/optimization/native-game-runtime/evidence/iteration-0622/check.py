"""Verify the sealed V59 component build and the exact local comparison report."""
from pathlib import Path
import runpy,struct,hashlib,re,json,sys
where=Path(__file__).resolve().parent
repo=Path.cwd()
ev=repo/'docs/optimization/native-game-runtime/evidence'
w=repo/'build/native-game-runtime/iteration-0622'
prev=w.parent/'iteration-0620'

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
names=['prepare.py','edits.json','v59_point_sight.h','source.json','point.c','point.cmd',
       'compare.cmd','world_model.py','verify.py','WORLD.json','check.py']
for n in names:assert canon(w/n)==canon(where/n),n
p=runpy.run_path(str(where/'prepare.py'),run_name='verify')
src=read(w/'source.json')
parent=json.loads(sealed(620,'BUILD_INPUTS.json'))
live=json.loads(sealed(621,'BUILD_INPUTS.json'))
assert parent['experiment']=='E0622' and live['experiment']=='E0623'
assert src['before']==live['source']['before']==live['source']['after']==parent['source']['after']
assert len(p['after'])==1986 and len(src['changes'])==5
assert src['after']['sha256']=='9735669867693a12529c856ad9fc45231120d9ccb4d85f0ef447a8b69c7108c9'
assert src['revision_headers']==parent['source']['revision_headers']
assert parent['abi']==live['abi']==[85,61] and parent['protocol']==live['protocol']==61
assert seal((prev/'game-fields/bin/qagamex86.dll').read_bytes())==parent['artifacts']['qagamex86.dll']
program=seal(Path(sys.argv[1]).read_bytes())
world=read(w/'WORLD.json')
assert program['sha256']==world['engine']=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
helpers=[(341,'verify_retail_grenade_engine_paths.py'),(343,'verify_retail_brush_sight.py'),(346,'verify_retail_server_sight.py')]
refs={f:seal(sealed(i,f)) for i,f in helpers}
expected={'fixture':(3839,0,2284,1396,81,78),'pathfinder':(18400,6046,11089,1730,230,5351),
          'burnville':(15854,3184,12293,1398,417,1746)}
assert set(expected)==set(world['world'])
for k,(count,pairs,brush,clear,curve,terrain) in expected.items():
    u=world['world'][k]
    assert u['queries']==count==sum(u['cases'].values())==u['visits']['world']==u['visits']['prepared']
    assert u['outcomes']==dict(brush=brush,clear=clear,curve=curve,terrain=terrain)
    assert u['original']==u['candidate'] and u['visits']['sector']==clear
    assert u['regression'].get('pairs',0)==pairs
    if pairs:
        assert u['map_sha256']==seal((w.parent/'iteration-0344'/(k+'.bsp')).read_bytes())['sha256']
        assert u['cases']['curve_previous']==u['cases']['curve_cold']
        assert u['cases']['terrain_previous']==u['cases']['terrain_cold']
        assert u['cases']['brush_previous']==u['cases']['brush_cold']
    else:
        assert u['controls']['corner_entry_precision']==1 and u['controls']['separating_axis']==3
assert world['world']['burnville']['controls']=={'curve_cold':2}
assert seal(canon(w/'WORLD.json'))['sha256']=='a07b62162dcbcd07d2586f48169fd056ded0b5e9d54da6a364ae7a9b555ffdb5'

def mode(k):
    root=prev/'candidate-src' if k=='old' else w/'candidate-src'
    inputs={}
    users={}
    path=w/k
    for f in (path/'deps').glob('*.json'):
        info=read(f)['Data']
        source=Path(info['Source']).name.lower()
        assert source not in users
        users[source]=[]
        for name in [info['Source']]+info['Includes']:
            target=Path(name).resolve()
            if target.is_relative_to(root):
                key=target.relative_to(root).as_posix().lower()
                assert key.startswith('src/qcommon/') or key.startswith('src/game/'),key
            elif target==w/'point.c':key='point.c'
            else:
                assert 'microsoft visual studio' in name.lower() or 'windows kits' in name.lower(),target
                continue
            h=seal(target.read_bytes())
            assert inputs.setdefault(key,h)==h
            users[source].append(key)
    assert set(users)==set(('point.c v59_query.c v59_math.c v59_narrow.c v59_load.c v59_curve_build.c v59_polylib.c').split())
    assert ('src/qcommon/v59/v59_point_sight.h' in users['v59_query.c'])==(k!='old')
    if k!='old':
        for name,h in src['changes'].items():assert inputs[name]==h,name
    log=(path/'compile.log').read_bytes()
    warnings=re.findall(rb'warning (C\d+)',log)
    assert sorted(warnings)==[b'C4101']*7+[b'C4244']
    assert all(b'v59_load.c' in l for l in log.splitlines() if b'warning ' in l)
    binary=(path/'test.exe').read_bytes()
    pe=struct.unpack_from('<I',binary,60)[0]
    assert binary[pe:pe+6]==b'PE\0\0L\x01'
    assert (b'clang_rt.asan' in binary.lower())==(k=='asan')
    return {'test':seal(binary),'inputs':aggregate(inputs),'local_files':len(inputs),
            'units':len(users),'dependencies':aggregate(users),'warnings':{'C4101':7,'C4244':1}}
builds={k:mode(k) for k in ('old','plain','asan')}
for k in ('inputs','local_files','dependencies'):
    assert builds['plain'][k]==builds['asan'][k]
rec={'experiment':'E0624','base':'E0622','diagnostic_parent':'E0623','source':src,
     'abi':parent['abi'],'protocol':parent['protocol'],'abi_basis':'E0622 inherited, no module link',
     'components':builds,'original_engine':program,'fixtures':refs,
     'inputs':{k:seal(canon(w/k)) for k in names},
     'observed':{'world':seal(canon(w/'WORLD.json')),'integer_queries':38093,'regression_pairs':9230,
                 'entity_tree':'empty','actor_integrated':False,'live_game':False}}
data=(json.dumps(rec,indent=2,sort_keys=True)+'\n').encode()
out=where/'BUILD_INPUTS.json'
if out.exists():assert canon(out)==data
else:out.write_bytes(data)
print('PASS',seal(data),builds['plain']['local_files'])
