from pathlib import Path
import runpy,subprocess,re,hashlib,json,sys
source=Path(__file__).parent
ctx=runpy.run_path(str(source/'paired_lf.py'),run_name='verify')
top=ctx['top']
paired=top/'paired'
bound=top/'owner-study/integration'
base=top.parent/'iteration-0597'
staged=ctx['out']
prior=top.parent/'iteration-0589'
docs=Path('docs/optimization/native-game-runtime/evidence')
def previous(n,f):
    p=docs/f'iteration-{n:04d}'
    raw=ctx['lf']((p/f).read_bytes())
    assert ctx['pin'](raw)==ctx['read'](p/'MANIFEST.json')['files'][f]
    return json.loads(raw)
def digest(p):return ctx['pin'](p.read_bytes())
def put(p,d):
    b=(json.dumps(d,indent=2,sort_keys=True)+'\n').encode()
    if __name__!='verify' and not p.exists():
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
proof=previous(597,'BUILD_INPUTS.json')
control=ctx['read'](top/'BUILD_INPUTS.json')
change=ctx['read'](top/'owner-study/source.json')
extra=ctx['read'](top/'owner-study/PILOT.json')
assert extra['source']==change and control['source']['after']==change['before']
assert ctx['read'](bound/'PAIRED_SET.json')==ctx['receipt']
report=dict(parent=ctx['parent'],source_set=change['after'],paired=ctx['receipt'],production_build=False,
    approved_common_only=False,abi=[85,61],protocol=61,targets={},tools={},artifacts={},pilot=control['experiment'])
for k in ('abi.exe','pair.exe'):
    report['tools'][k]=digest(top.parent/'iteration-0458'/k)
    assert report['tools'][k]==proof['tools'][k]
for a,b in [('paired-abi.txt','ABI_PAIR.txt'),('paired-game.txt','ABI_GAME.txt')]:
    assert (top/a).read_text('utf-8-sig').strip()==(top/b).read_text('utf-8-sig').strip(),a
assert b'#define COD1_STATE_PROTOCOL 61 ' in (staged/'src/game/q_shared.h').read_bytes()
for k in ('tools/build_windows.ps1','tools/build_windows.py','tools/windows-headers.json','tools/windows-x86.json'):
    report['tools'][k]=digest(staged/k)
    assert (staged/k).read_bytes()==ctx['lf'](ctx['git']('show',ctx['parent']+':'+k))
headers=ctx['headers']
targets=ctx['read'](staged/'tools/windows-x86.json')
after={k.lower():v for k,v in ctx['after'].items()}
active=set(n.lower()for group in headers.values()for n in group)
names={k.lower()for k in ctx['names']}
hit=set()
updated={k.lower()for k in change['changes']}
uses=set()
inputs=(paired/'obj/inputs').resolve()
for n,t in targets.items():
    zone=paired/'obj'/n
    groups={k.lower():g.get('headers')for g in t['compile']for k in g['sources']}
    files={}
    dep=list((zone/'dependencies').glob('*.json'))
    for f in dep:
        r=ctx['read'](f)['Data']
        key=Path(r['Source']).relative_to(inputs).as_posix().lower()
        chosen=groups.pop(key)
        view={k.lower():v.lower()for k,v in headers.get(chosen,{}).items()}
        for entry in [r['Source']]+r['Includes']:
            entry=Path(entry)
            if not entry.is_relative_to(inputs):continue
            local=entry.relative_to(inputs).as_posix().lower()
            name=view.get(local,local)
            assert name in after,name
            if name in updated:
                assert n=='game',n
                uses.add(name)
            if name in names:hit.add(name)
            if name not in files:
                assert digest(staged/name)==after[name]
                if local not in active:assert digest(entry)==after[name]
                files[name]=after[name]
    assert not groups,groups
    receipt=proof['targets'][n]
    if n=='game':
        before=ctx['read'](top/'game-inputs.json')
        assert ctx['agg'](before)==control['targets']['game']['revision_aware_inputs']
        assert set(files)=={k.lower()for k in before}
        raw={}
        for k,v in before.items():
            assert digest(top/'candidate-src'/k)==v
            data=(ctx['s']/k).read_bytes()
            raw[k]=ctx['pin'](data)
            assert ctx['pin'](ctx['lf'](data))==files[k.lower()]
        assert {k.lower()for k in before if before[k]!=raw[k]}==updated
        put(bound/'PILOT_GAME_INPUTS.json',raw)
    else:assert ctx['agg'](files)==receipt['inputs'],n
    logs=b'\n'.join(p.read_bytes() for p in sorted(zone.glob('*.log')))
    assert not any(word in logs for word in (b'C4013',b'C4098',b'error C',b'error LNK',b'error D'))
    issues=logs.count(b'warning C')
    assert issues==receipt['warnings'] and len(dep)==receipt['tu'],(n,issues,len(dep),receipt['warnings'])
    report['targets'][n]=dict(units=len(dep),inputs=ctx['agg'](files),warnings=issues,compiler_logs=ctx['pin'](logs))
    print(n,len(dep),len(files),issues,flush=True)
assert updated==uses and names==hit,(updated-uses,names-hit)
assert sum(v['units'] for v in report['targets'].values())==299
assert sum(v['warnings']for v in report['targets'].values())==2127
where=docs/'iteration-0597'
layout=runpy.run_path(str(where/'layout.py'),run_name='verify')
for k in proof['artifacts']:
    p=paired/'bin'/k
    value=p.read_bytes()
    secs,positions=layout['inspect'](value)
    old=(base/'full/bin'/k).read_bytes()
    assert ctx['pin'](old)==proof['artifacts'][k]
    neutral=False
    if len(old)==len(value) and layout['inspect'](old)==(secs,positions):
        skip=[(i,4)for i in positions]
        neutral=layout['zeroed'](old,skip)==layout['zeroed'](value,skip)
    report['artifacts'][k]=dict(**ctx['pin'](value),same_except_two_timestamp_fields_as_e0599=neutral)
    print(k,neutral,report['artifacts'][k]['sha256'])
put(bound/'PAIRED_BUILD.json',report)
