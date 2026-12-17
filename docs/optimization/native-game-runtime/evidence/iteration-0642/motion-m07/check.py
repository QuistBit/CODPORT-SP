"""M07. Deterministic overlay and synthetic log tests, no GAME execution."""
import json,re,sys
from pathlib import Path
from observe import plan,apply,sha,parse,emit,FILES,VM_FIELDS,GROUPS,PINS

def require(test):
    if not test:raise ValueError('invariant')

def reject(f,*args):
    try:f(*args)
    except ValueError:return
    raise ValueError('unexpected acceptance')

def check(root,version):
    data=plan(root,version)
    require(set(data)==set(FILES))
    for path,info in data.items():
        before=(root/path).read_bytes()
        args=info['before'],info['actions']
        after=apply(before,*args)
        require(sha(after)==info['after'])
        reject(apply,before+b'!',*args)
        reject(apply,after,*args)
        for act in info['actions']:
            wire=act['insert'].encode('ascii')
            require(after.count(wire)==1)
            after=after.replace(wire,b'',1)
        require(after==before)
    return dict(pinned=len(PINS[version]),refusals=2*len(data),files={
       p:dict(lines=[a['line'] for a in v['actions']],sha256=v['after']) for p,v in data.items()})

def example(tag,stage,fields):
    # Exercise format as emitted by the generator, including argument widths.
    code=emit(tag,fields,tag!='V')
    fmt=code.split('"')[1].removesuffix('\\n').replace('%llu','%d')
    numbers={'id':8,'stage':stage,'epoch':2**40+9,'slot':12,'birth':6,'lease':13,
             'assignment':20 if stage==0 else 21,'node':71 if stage==0 else 91,
             'task':2**42+3,'clock':42,'main':923,'assigned':1,'leaf':719,
             'radius':0x42000000,'worldX':0xc0800000,'rawY':0x3f000000,'yaw':0xbf800000}
    expected=[k for k in (['id','stage'] if tag!='V' else [])]+list(fields)
    require(re.findall(r'(\w+)=%',fmt)==expected)
    line=fmt%tuple(numbers.get(k,0) for k in expected)
    record=parse('prefix '+line+'\r\n')
    for k in expected:
        val=record[k]
        if isinstance(val,dict):val=int(val['bits'],16)
        require(val==numbers.get(k,0))
    reject(parse,line.rsplit(' ',1)[0])
    reject(parse,line+' slot=2')
    reject(parse,line.replace('=', '=oops',1))
    return record,line

if __name__=='__main__':
    r={v:check(Path(p),v) for v,p in zip(PINS,sys.argv[1:],strict=True)}
    require(len(r)==2)
    for stage in range(3):
        for tag,group in GROUPS.items():
            rec,line=example(tag,stage,group)
            if tag=='P':
                require([rec[k]['value'] for k in ('radius','worldX','rawY','yaw')]==[32,-4,0.5,-1])
                reject(parse,line.replace('radius=42000000','radius=4200000'))
    v,line=example('V',1,VM_FIELDS)
    reject(parse,line.replace('slot=12','slot=18446744073709551616'))
    require(parse('[M07 LIMIT] host')==dict(limit='host') and parse('other') is None)
    r['synthetic']=dict(records=10,malformed_rejected=34,limit=True,unrelated_ignored=True)
    print(json.dumps(r,indent=2,sort_keys=True))
