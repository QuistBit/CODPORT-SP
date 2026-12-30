from pathlib import Path
import json,struct,hashlib,runpy
w=Path('build/native-game-runtime/iteration-0457').resolve()
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
prev=w.parent/'iteration-0456'
source=prev/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
r=dict(experiment='E0459',parent='7e4aee8ed214b020a3f49fdd03a32c999a7cd82a',components={},tools={})
for f in ('iteration-0341/verify_retail_grenade_engine_paths.py','iteration-0402/audit.py',
          'iteration-0404/exchange.py','iteration-0407/original.py','iteration-0411/original.py',
          'iteration-0412/original.py','iteration-0435/math.py','iteration-0456/BUILD_INPUTS.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    m=read(p.parent/'MANIFEST.json')
    assert entry==m.get('files',m)[p.name],f
    r['tools'][f]=entry
base=read(ev/'iteration-0456/BUILD_INPUTS.json')
files={p.relative_to(source).as_posix():pin(p.read_bytes()) for p in (source/'src').rglob('*') if p.is_file()}
assert len(files)==base['isolated']['count']==1915
assert aggregate(files)==base['isolated']['all']
r['source_set']=base['isolated']['all']
for name in ["QUESTION.txt","original.py","ORIGINAL.json","scripted_link.h","probe.c","probe.cmd","plain.txt","prepare.py","paired.cmd","paired-plain.txt","check.py"]:
    assert text(where/name)==text(w/name),name
runpy.run_path(str(where/'prepare.py'),run_name='verify')
j=w/'joint'
r['resources']={p.relative_to(j).as_posix():pin(p.read_bytes()) for p in [j/'first.atr',j/'second.atr',*(j/'vfs').rglob('*')] if p.is_file()}
assert r['resources']==base['resources']
def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local
prevdeps=deps((prev/'joint/paired-plain/deps').glob('*.json'))
assert aggregate({k.split('/',1)[1]:v for k,v in prevdeps.items()})==base['components']['plain']['inputs']
for name in ('plain','asan'):
    for paired in (False,True):
        key='paired-'+name if paired else name
        folder=j/key
        items=list((folder/'deps').glob('*.json')) if paired else [w/(key+'.json')]
        assert len(items)==(9 if paired else 1)
        local=deps(items)
        if paired:
            for k,v in local.items():
                if '/joint/' in k and not k.endswith(('/host.c','/engine.c','/reselect.inc')):
                    assert v==prevdeps[k.replace('iteration-0457','iteration-0456')],k
        else:assert len(local)==6
        log=(folder/'compile.log' if paired else w/(key+'.log')).read_bytes()
        assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
        exe=folder/'test.exe' if paired else w/(key+'.exe')
        out=(j if paired else w)/(key+'.txt')
        output=out.read_bytes()
        assert output==(w/('paired-plain.txt' if paired else 'plain.txt')).read_bytes()
        assert b'PASS' in output and b'ERROR' not in output
        if paired:
            for line in (b'root=3 named=3 pose=3',b'same=1 changed=1 scan=1 dropped=0',
                         b'load=1 start=1 prepare=1 advance=1'):
                assert output.count(line)==2
        else:
            assert b'PASS 6 records 12 linked 6 detach 6 unbound 18 refusals' in output
            assert max(map(float,output.splitlines()[-1].split()))<.0004
        r['components'][key]=dict(inputs=aggregate(local),count=len(local),binary=pin(exe.read_bytes()),
             output=pin(output),warnings=log.count(b'warning C'),compile=pin(log))
        write(w/(key+'-inputs.json'),local)
for k in ('','paired-'):
    assert r['components'][k+'plain']['inputs']==r['components'][k+'asan']['inputs']
orig=read(w/'ORIGINAL.json')
for k,path in [('game',Path('C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/gamex86.dll')),
               ('engine',Path('../2026-12-02/new-chat/work/native-automation/iteration-0078/ENGINE-memory-fixed-pe.bin')),
               ('private',w/'samples.bin')]:
    v=pin(path.read_bytes())
    assert v['sha256']==orig['private_sha256' if k=='private' else k]
    r.setdefault('original',{})[k]=v
rows=orig['rows']
assert len(rows)==12 and orig['private_bytes']==6*1064
ticks=[t for s in rows for t in s['ticks']]
assert all(t['entries']==2 and t['body']==t['think']==1 and t['count']==t['events'].count(66) for t in ticks)
for s in rows:
    assert s['type'] in (4,7)
    assert s['distinct_double']==([True] if s['mode'] in ('retire','lost') else [])
    for t in s['ticks']:
        if t['count']==2:assert t['events']==['free',66,66]
    assert s['order'].count('0x20045250')==(3 if s['mode']=='retire' else 0 if s['mode']=='root' else 2)
stats=dict(entries=len(ticks)*2,bodies=len(ticks),due_think=len(ticks),publications=sum(t['count'] for t in ticks),
           doubles=sum(t['count']==2 for t in ticks),updates=sum(s['order'].count('0x20013590') for s in rows),
           ordinary_links=sum(s['order'].count('0x20045670') for s in rows),
           delta=sum(s['order'].count('0x20045250') for s in rows),
           calls111=sum(t['events'].count(111) for t in ticks),
           calls134=sum(t['events'].count(134) for t in ticks))
assert list(stats.values())==[76,38,38,42,4,36,6,22,32,20],stats
r['observed']=stats
write(w/'BUILD_INPUTS.json',r)
print(stats)
for k,v in r['components'].items():print(k,v['count'],v['warnings'])
