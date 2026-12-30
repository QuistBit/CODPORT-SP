"""Read-only extension of the A16 post-process witness. No path strings are printed."""
import hashlib,json,re,sys
from pathlib import Path
if not __debug__:
    raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audio-a16'))
import life

def tag(raw):
    assert raw and b'\0' not in raw
    h=14695981039346656037
    for byte in raw:
        h=((h^byte)*1099511628211)&((1<<64)-1)
    return h

def record(data,label,fields):
    hits=[(i,x) for i,x in enumerate(data.splitlines(),1) if label in x]
    assert len(hits)==1
    i,line=hits[0]
    assert line.count(label)==1
    items=line.split(label)[1].decode('ascii').split()
    keys=fields.split()
    assert len(items)==len(keys)
    r=dict(line=i)
    for k,item in zip(keys,items):
        key,sep,v=item.partition('=')
        assert k==key and sep
        if key in ('path','alias'):
            assert re.fullmatch('[0-9a-f]{16}',v)
            r[key]=int(v,16)
        else:
            assert re.fullmatch('[0-9]{1,20}',v)
            r[key]=int(v)
            assert r[key]<2**64
    return r

def witness(data):
    a=record(data,b'[A16 LIFE] ','owner gen seq cookie res blocks pre revisit eligible end')
    b=record(data,b'[A18 ADD] ','owner gen seq first cookie res slot handle chan rate length path alias bound seen nz')
    assert a['line']<b['line'] and b['owner']==178 and b['bound']==1
    assert all(a[k]==b[k]>0 for k in ('owner','gen','seq','cookie','res'))
    assert 0<b['first']<=b['seq'] and (0<=b['slot']<32 or 45<=b['slot']<77)
    assert min(b[k] for k in ('handle','path','alias','rate','length'))>0
    assert 0<a['pre']+a['revisit']<=a['blocks'] and b['seen']==a['eligible']>0
    assert b['nz']<=b['seen']<=4096*a['blocks']
    return b

def inspect(data):
    result=life.inspect(data)
    b=witness(data)
    rows=life.parse(data)
    pubs=[r for r in rows if r['tag']=='PUBLISH']
    assert b['first'] in {r['s'] for r in pubs}
    assert all((r['cookie'],r['slot'],r['res'])==(b['cookie'],b['slot'],b['res']) for r in pubs)
    assert b['line']<next(r['line'] for r in rows if r['tag']=='E0607 STOP')
    result.update(mixer='NONZERO_ADDITION' if b['nz'] else 'ZERO_ADDITION',
                  count=b['nz'],seen=b['seen'],delivery='UNVERIFIED',file_identity='UNVERIFIED')
    return result

if __name__=='__main__':
    try:
        data=Path(sys.argv[1]).read_bytes()
        assert hashlib.sha256(data).hexdigest()==sys.argv[2].lower()
        answer=inspect(data)
    except (AssertionError,ValueError,TypeError,IndexError,KeyError,OSError):
        print('UNVERIFIED')
        sys.exit(2)
    print(json.dumps(answer,sort_keys=True))
