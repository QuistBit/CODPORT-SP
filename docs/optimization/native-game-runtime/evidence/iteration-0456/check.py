from pathlib import Path
import json,struct,hashlib,runpy
w=Path('build/native-game-runtime/iteration-0456').resolve()
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
prev=w.parent/'iteration-0454'
source=prev/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
r=dict(experiment='E0458',parent='4c93fb1a2c5815fcae81cfc68ce3ca188c444398',components={},tools={})
for f in ('iteration-0441/original.json','iteration-0442/original.py','iteration-0454/BUILD_INPUTS.json','iteration-0454/reference.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert entry==read(p.parent/'MANIFEST.json')['files'][p.name]
    r['tools'][f]=entry
base=read(ev/'iteration-0454/BUILD_INPUTS.json')
def source_set(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
files=source_set(source)
assert len(files)==base['isolated']['count']==1914
assert aggregate(files)==base['isolated']['all']
r['source_set']=base['isolated']['all']
for name in ["QUESTION.txt","original.py","original.json","prepare.py","g_cod1_player_trail.h","prod.cmd","joint.py","exercise.inc","joint.cmd","plain.txt","check.py"]:
    assert text(where/name)==text(w/name),name
def deps(folder,basedir,count):
    local={}
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==count
    for p in items:
        data=json.loads(p.read_bytes())['Data']
        for k in [data['Source']]+data['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(basedir):
                local[entry.relative_to(basedir).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local
assert aggregate(deps(prev/'joint/paired-plain',prev,9))==base['components']['plain']['inputs']
runpy.run_path(str(where/'prepare.py'),run_name='verify')
runpy.run_path(str(where/'joint.py'),run_name='verify')
candidate=w/'candidate-src'
sets=source_set(candidate)
changed={k:v for k,v in sets.items() if files.get(k)!=v}
assert len(sets)==1915 and set(files)<=set(sets)
assert set(changed)=={'src/game/'+name for name in ('bg_pmove.c','g_main.c','g_cod1_player_trail.h','g_cod1_player_lifetime.inc')}
r['isolated']=dict(count=len(sets),changes=changed,all=aggregate(sets))
print(r['isolated']['all'])
j=w/'joint'
r['resources']={p.relative_to(j).as_posix():pin(p.read_bytes()) for p in [j/'first.atr',j/'second.atr',*(j/'vfs').rglob('*')] if p.is_file()}
assert r['resources']==base['resources']
for key in ('prod','plain','asan'):
    prod=key=='prod'
    folder=w/'prod' if prod else j/('paired-'+key)
    local=deps(folder,w,3 if prod else 9)
    for k in ('bg_cod1_link_move.h','g_cod1_player_lifetime.inc','g_cod1_player_trail.h','bg_cod1_link_posture.h','g_cod1_player_lifetime.h'):
        assert any(p.endswith('/'+k) for p in local)
    log=(folder/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    result=dict(count=len(local),inputs=aggregate(local),warnings=log.count(b'warning C'))
    write(w/(key+'-inputs.json'),local)
    if prod:
        result['objects']={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')}
        assert len(result['objects'])==3
    else:
        transcript=(j/(folder.name+'.txt')).read_bytes()
        assert transcript==(w/'plain.txt').read_bytes()
        stream=(folder/'ps.bin').read_bytes()
        assert len(stream)==18*1568 and stream==(j/'paired-plain/ps.bin').read_bytes()
        result.update(binary=pin((folder/'test.exe').read_bytes()),state=pin(stream),log=pin(transcript))
    print(key,len(local),result['warnings'])
    r['components'][key]=result
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']
original=read(w/'original.json')
r['original']={k:original[k] for k in ('cgame','game','metadata')}
for k in ('game','cgame'):assert base['original'][k]==original[k]
rows=text(w/'plain.txt').splitlines()
assert rows[-2:]==['commands=51 links=15 areas=11 timer=62','PASS physical=6 detach=6 interrupts=18']
def parse(tag):
    return [dict(x.split('=') for x in line.split()[1:]) for line in rows if line.startswith(tag+' ')]
def f(v):return struct.pack('<f',float(v))
traces=original['rows']
series=original['series']
assert len(traces)==11 and all(not traces[k]['entry'] for k in (3,4,10))
assert traces[9]['entry'][-1]&0x4000
assert len(series)==len(parse('trail'))==7
for port,retail in zip(parse('trail'),series):
    assert [int(port[k]) for k in ('last','head')]==retail['trail'][:2]
    assert int(port['n'])==retail['order'].count('eye')
    assert [float(port[k]) for k in 'xyz']==retail['previous'][0]
    assert int(port['prior'])==retail['previous'][1]
clocks=[row for row in parse('clock') if 'index' in row]
for a,b in zip(clocks,traces[5:8]):
    assert [int(a[k]) for k in ('prior','target','steps')]==[b['entry'][0],b['final'],len(b['times'])]
assert len(clocks)==3
runs=parse('command')
assert len(runs)==12 and [x['steps'] for x in runs]==['7','1']*6
prior=read(ev/'iteration-0454/reference.json')
for k,line in enumerate(runs):
    if k<6:assert dict(line,backend='1')==runs[k+6]
    sample=traces[(k%6)//2]
    expected=prior[line['case']][-2+int(line['after'])]
    assert int(line['target'])==expected[0] and f(line['eye'])==f(expected[3])
    if not int(line['after']):
        assert sample['final']==expected[0] and f(sample['eye'])==f(line['eye'])
        assert sample['times']==[16958,16966,16974,16982,16990,16998,17000]
        assert sample['order'].count('trail')==sample['order'].count('eye')==1
        assert sample['bounds']==[-15,-15,0,15,15,72]
    assert [f(line[k]) for k in 'xyz']==list(map(f,sample['trail'][3]))
    assert [int(line['mask'],16),sample['entry'][4]]==([0x10001,0x810011] if line['case']=='2' else [0x2010001,0x281c011])
assert len(parse('physical=106'))+len(parse('physical=104'))==6
for line in [line for line in rows if line.startswith('physical=')]:
    assert line.split('alloc=')[1].split(' ')[0]==line.split('free=')[1]
r['observed']=dict(requests=51,success=15,main_pairs=6,clock_replays=3,completed_steps=56,partial_steps=6,duplicate_or_minus100=12,early_stale=12,late_activity=6,rebirth_refusal=6,area_queries=11,physical_tails=6,detach=6,series_ticks=[500,501,502,1001,1002,1002,1503],samples=[501,1002,1503],previous_times=[0,0,0,0,501,501,1002],masks=dict(port=[0x2010001,0x10001],original=[0x281c011,0x810011]))
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])
