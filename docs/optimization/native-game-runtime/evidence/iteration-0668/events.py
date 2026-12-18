"""Verify event order and lifetime cases in the three captured x86 runs."""
from pathlib import Path
import hashlib,sys,json
if not __debug__:raise RuntimeError('checks required')
here=Path(__file__).resolve().parent
def read(name):return json.loads((here/name).read_bytes())
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def put(path,data):
    if path.exists():assert path.read_bytes()==data
    else:
        with path.open('xb') as f:f.write(data)
def lines(key,record):
    r=read(record)
    assert r['status']==0 and r['stderr']==pin(b'')
    comp=read('LIFETIME.json' if key=='lifetime' else 'COMPONENT.json')
    assert comp['output']['probe.exe']==r['exe']
    if key!='lifetime':assert r['mode']==key
    dest=here/(key+'.txt')
    if sys.argv[1:]==['--record-local']:
        w=here/('joint-life' if key=='lifetime' else 'joint')
        raw=(w/(key+'.stdout')).read_bytes()
        assert pin(raw)==r['stdout'] and (w/(key+'.stderr')).read_bytes()==b''
        data=raw.replace(b'\r\n',b'\n')
        put(dest,data)
    data=dest.read_bytes().replace(b'\r\n',b'\n')
    assert pin(data.replace(b'\n',b'\r\n'))==r['stdout']
    assert data.endswith(b'\n') and not b'\r'in data
    return data.decode('ascii').splitlines()
def events(key):
    s=lines(key,key+'.json')
    assert len(s)==10 and s[0]=='mode='+key
    assert s[9]=='refused publication=10 malformed_cursor=2'
    a=int(key=='authored')
    data=[]
    for j,(prev,clip) in enumerate([(900,887),(900,888),(896,897),(899,899)]):
        compact=prev==900
        count=(7 if compact else 10)+a
        branches=46+int(compact)+a
        attempts=(13 if compact else 15)+2*a
        labels=['51.1.0=1660/1'] if a else []
        for g in range(89,94):
            labels.append(f'{g}.1.0=1660/1')
            if not compact or g==90:labels.append(f'{g}.1.1={clip}/3')
            if compact and g==90:labels.append('90.2.0=1660/1')
        assert len(labels)==len(set(labels))==count
        assert s[1+2*j]==f'{prev}->{clip} steps={branches} packets={count} attempts={attempts} registers: ' + ' '.join(labels)+' equal'
        first,tick=(51,17250) if a else (89,19150)
        assert s[2+2*j]==f'dialogue={a} split={a} first={first} tick={tick} last=93 imported_ticks=46'
        data.append(dict(before=prev,after=clip,delivered=count,attempts=attempts,branches=branches,
                         dialogue=a,first_ms=tick,emissions=labels))
    totals={k:sum(item[k]for item in data) for k in ('delivered','attempts','branches','dialogue')}
    assert list(totals.values())==[34+4*a,56+8*a,186+4*a,4*a]
    return dict(pairs=data,per_implementation=totals,elapsed_ticks_per_implementation=184,
                rejected_publications_both=10,bad_cursor_both=2)
def lifetime():
    s=lines('lifetime','lifetime-run.json')
    rows=[(1,1,0,1781,296),(1,0,0,1781,60),(1,1,0,1781,296),(2076,0,1,1,654),
          (63,0,1,2,654),(63,0,0,2,654),(1,0,1,1781,60),(63,1,1,2,2075),
          (63,1,0,2,2075),(1,1,1,1781,296),(2,0,0,2,653),(2076,1,1,1,2076)]
    assert len(s)==len(rows)+1
    for line,t in zip(s,rows):
        assert line=='root=%d dense=%d prepared=%d cancelled=%d names=%d'%t
    count=sum(r[3]for r in rows)
    # Shapes 3, 1, 2 and 4 have 4, 2, 1 and 1 direct children here.
    masks=sum({1:4,63:2,2076:1,2:1}[r[0]]for r in rows)
    assert count==8917 and masks==31 and s[-1]==f'reload masks={masks} identical removals={count}'
    return dict(comparisons=len(rows),prepared=sum(r[2]for r in rows),fallback=sum(1-r[2]for r in rows),
                identical_masks=masks,removal_calls_per_implementation=count)
def evaluate():
    a=events('implicit')
    b=events('authored')
    for l,r in zip(a['pairs'],b['pairs']):
        assert l['emissions']==r['emissions'][1:]
        assert all(not e.endswith('/2')for e in r['emissions'])
    result=dict(implicit=a,authored=b,lifetime=lifetime(),synthetic=True,VM_wake=False,
                game_started_here=False,hardware_cost_proven=False)
    if sys.argv[1:]==['--record-local']:put(here/'RESULTS.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
    assert result==read('RESULTS.json')
    print('E0670 per side',a['per_implementation'],b['per_implementation'],result['lifetime'])
if __name__=='__main__':
    assert sys.argv[1:] in (['--check'],['--record-local'])
    evaluate()
