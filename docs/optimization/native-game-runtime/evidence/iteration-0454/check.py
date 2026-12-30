from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0454').resolve()
prev=w.parent/'iteration-0449'
s=prev/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((prev/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1912
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==5 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='65fdb79c0c2fdd8db765c861ece69101b3a7be3957d454ce6fd6062e22c3657e'
import runpy
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
assert source==json.loads((ev/'iteration-0449/BUILD_INPUTS.json').read_bytes())['source']
r=dict(experiment='E0456',parent='e533013e687d31fbc6fd12aed85682cdc6e55695',source_set=source['source_hash_set'],components={},tools={})
for f in ('iteration-0443/BUILD_INPUTS.json','iteration-0449/BUILD_INPUTS.json','iteration-0451/BUILD_INPUTS.json','iteration-0451/original.py','iteration-0450/provider.py','iteration-0442/original.py','iteration-0441/original.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert entry==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]
    r['tools'][f]=entry
for name in ["QUESTION.txt","prepare.py","input.inc","gate.inc","edge.inc","entry.inc","movement.inc","prod.cmd","joint.py","exercise.inc","unused.inc","joint.cmd","plain.txt","reference.py","reference.json","curves.py","curve.inc","prior.txt","check.py"]:
    assert (where/name).read_text(encoding="utf-8-sig")== (w/name).read_text(encoding="utf-8-sig"),name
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
old=w.parent/'iteration-0443'
reference=json.loads((ev/'iteration-0443/BUILD_INPUTS.json').read_bytes())['components']['joint']['plain']
assert aggregate(deps(old/'joint/paired-plain',old,6))==reference['inputs']
motion=json.loads((w.parent/'iteration-0451/plain-inputs.json').read_bytes())
assert aggregate(motion)==json.loads((ev/'iteration-0451/BUILD_INPUTS.json').read_bytes())['components']['plain']['inputs']
for file,raw in motion.items():
    assert pin((w.parent/file).read_bytes())==raw
runpy.run_path(str(where/'prepare.py'),run_name='verify')
runpy.run_path(str(where/'joint.py'),run_name='verify')
candidate=w/'candidate-src'
sets={p.relative_to(candidate).as_posix():pin(p.read_bytes()) for p in (candidate/'src').rglob('*') if p.is_file()}
changed={k:v for k,v in sets.items() if files.get(k.lower())!=v}
assert len(sets)==1914 and len(changed)==7 and set(files).issubset({k.lower() for k in sets})
r['isolated']=dict(count=len(sets),changes=changed,all=aggregate(sets))
print(r['isolated']['all'])
j=w/'joint'
r['resources']={p.relative_to(j).as_posix():pin(p.read_bytes()) for p in [j/'first.atr',j/'second.atr',*(j/'vfs').rglob('*')] if p.is_file()}
assert len(r['resources'])==12
for key in ('prod','plain','asan'):
    prod=key=='prod'
    folder=w/'prod' if prod else j/('paired-'+key)
    local=deps(folder,w,4 if prod else 9)
    for k in ('g_cod1_entity_links.inc','bg_cod1_link_move.h','g_cod1_player_lifetime.inc','bg_cod1_link_posture.h','g_cod1_player_lifetime.h'):
        assert any(p.endswith('/'+k) for p in local)
    log=(folder/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    result=dict(count=len(local),inputs=aggregate(local),warnings=log.count(b'warning C'))
    write(w/(key+'-inputs.json'),local)
    if prod:
        result['objects']={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')}
        assert len(result['objects'])==4
    else:
        transcript=(j/(folder.name+'.txt')).read_bytes()
        assert transcript==(w/'plain.txt').read_bytes()
        stream=(folder/'ps.bin').read_bytes()
        assert len(stream)==18*1568 and stream==(j/'paired-plain/ps.bin').read_bytes()
        result.update(binary=pin((folder/'test.exe').read_bytes()),state=pin(stream),log=pin(transcript))
    print(key,len(local),result['warnings'])
    r['components'][key]=result
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']
rows=(w/'plain.txt').read_text().splitlines()
assert rows[-2:]==['post calls=90 changed=0','PASS physical=6 detach=6 interrupts=42']
runs=[dict(x.split('=') for x in line.split()[1:]) for line in rows if line.startswith('bound ')]
assert len(runs)==12 and [x['steps'] for x in runs]==['7','1']*6
for k in range(6):
    assert dict(runs[k],backend='1')==runs[k+6]
    assert int(runs[k]['case'])==k//2*2 and int(runs[k]['target'])==17000+50*(k%2)
assert rows.count('signals=1 wakes=1 partial_currents=1 slices=2')==4
assert rows.count('signals=2 wakes=1 partial_currents=2 slices=0')==2
for line in [line for line in rows if line.startswith('physical=')]:
    assert line.split('alloc=')[1].split(' ')[0]==line.split('free=')[1]
r['observed']=dict(commands=12,slices=48,after_timer=90,interrupted=42,post_ps_net_changes=0,tail_published=6,detached=6,dead=2,rebound_identical=2,profiles=runs[:6])
import struct
r['original']=json.loads((ev/'iteration-0451/BUILD_INPUTS.json').read_bytes())['original']
reference=json.loads((w/'reference.json').read_bytes())
assert set(reference)=={'0','2','4'}
for line in runs:
    expected=reference[line['case']][-2+int(line['after'])]
    assert int(line['target'])==expected[0] and not expected[1]
    assert struct.pack('<f',float(line['eye']))==struct.pack('<f',expected[3])
assert r['components']['plain']['state']==r['components']['asan']['state']
stock=(w/'curves.bin').read_bytes()
assert len(stock)==5*101*4
narrow=(j/'paired-plain/narrow.bin').read_bytes()
for m in ['paired-plain','paired-asan']:
    assert stock==(j/m/'wide.bin').read_bytes()
    assert narrow==(j/m/'narrow.bin').read_bytes()
assert len(narrow)==len(stock)
bad=[[i for i in range(101) if narrow[k*404+i*4:k*404+i*4+4]!=stock[k*404+i*4:k*404+i*4+4]] for k in range(5)]
print('curve delta',bad)
assert 46 in bad[1]
old=(w/'prior.txt').read_text()
assert old.count('eye=50.2399979')==2 and old.replace('eye=50.2399979','eye=50.2400017')==(w/'plain.txt').read_text()
r['curves']=dict(order=['duck','stand','prone','fastprone','rise'],samples=505,original_and_wide=pin(stock),narrow=pin(narrow),mismatch_percent=bad,prior_count=sum(map(len,bad)),wide_count=0)
write(w/'BUILD_INPUTS.json',r)
print("Twelve time and eye samples matched the two original modules")
