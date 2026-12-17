"""Reconstruct the two compiled ENGINE input views, including A23, from the pinned candidate tree."""
from pathlib import Path
import difflib,hashlib,json,sys
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
w=Path('build/native-game-runtime/iteration-0653').resolve()
s=w/'candidate-src'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return json.loads(p.read_bytes())
def digest(o):return pin(json.dumps(o,separators=(',',':'),sort_keys=True).encode())
transfer=read(here/'TRANSFER.json')
plan=read(here/'audio-a23/RESULT.json')
inputs=read(w/'wolf-inputs.json')
assert transfer['engine']==plan['engine'] and transfer['units']==plan['units']
units=plan['units']
assert {Path(k).stem:m['inputs']for k,m in units.items()}==dict(snd_dma=56,snd_mix=20)
def patch(a,b):
    x,y=a.splitlines(True),b.splitlines(True)
    rows=[]
    for op,i,j,p,q in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
        if op=='equal':continue
        rows.append([i,p,b''.join(x[i:j]).decode(),b''.join(y[p:q]).decode()])
    return dict(control=pin(a),candidate=pin(b),edits=rows)
def apply(d,data,reverse=False):
    a,b=('candidate','control') if reverse else ('control','candidate')
    assert pin(data)==d[a]
    lines=data.splitlines(True)
    step=0
    for i,p,t,u in d['edits']:
        if reverse:i,p,t,u=p,i,u,t
        assert p==i+step
        r=t.encode().splitlines(True)
        q=u.encode().splitlines(True)
        assert lines[p:p+len(r)]==r
        lines[p:p+len(r)]=q
        step+=len(q)-len(r)
    result=b''.join(lines)
    assert pin(result)==d[b]
    return result
def export(m,root):
    u=read(m)['units']
    assert u==units
    changes={}
    for key in u:
        mapping=u[key]['mapping']
        observed={}
        base={}
        for name,path in mapping.items():
            a=(s/path).read_bytes()
            assert pin(a)==inputs[path],path
            b=(root/Path(key).stem/name).read_bytes()
            observed[name]=pin(b)
            base[name]=pin(a)
            if a!=b:
                assert path.startswith('src/client/snd_')
                row=patch(a,b)
                assert path not in changes or changes[path]==row
                changes[path]=row
        assert digest(observed)==units[key]['after'] and digest(base)==units[key]['before']
        print('unit',key,len(mapping),digest(base))
    result=dict(engine=plan['engine'],mapping={k:u[k]['mapping']for k in u},changes=changes)
    data=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    file=w/'DELTA.json'
    if not file.exists():file.write_bytes(data)
    assert file.read_bytes()==data
    print('changed',list(changes),len(data),sum(len(d['edits'])for d in changes.values()))
def review():
    delta=read(here/'DELTA.json')
    assert delta['engine']==plan['engine'] and set(delta['mapping'])==set(units)
    used=set()
    files={}
    for key,paths in delta['mapping'].items():
        rows={}
        assert len(paths)==units[key]['inputs'] and paths[key]==key
        for local,path in paths.items():
            a=(s/path).read_bytes()
            assert pin(a)==inputs[path]
            if path in delta['changes']:
                d=delta['changes'][path]
                b=apply(d,a)
                assert a!=b and apply(d,b,True)==a
                used.add(path)
            else:b=a
            assert files.setdefault(path,b)==b
            rows[local]=pin(b)
        assert digest(rows)==units[key]['after']
    assert used==set(delta['changes'])
    assert used==set(plan['changes'])
    for name,v in plan['changes'].items():
        assert pin(files[name])==v['after'] and inputs[name]==v['before']
    return files
if __name__=='__main__':
    if len(sys.argv)>1:
        assert here==w and len(sys.argv)==3
        export(Path(sys.argv[1]),Path(sys.argv[2]))
    files=review()
    print('verified',len(files),'distinct compiled inputs')
