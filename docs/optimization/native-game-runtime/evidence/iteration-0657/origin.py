"""Verify the INIT observations in one sealed console. No command execution."""
from pathlib import Path
import math,struct,hashlib,runpy,sys,re
here=Path(__file__).parent.resolve()
def readprobe(name):
    return runpy.run_path(str(here/name),run_name='verify')
x42=readprobe('x42/check.py')['verify']
x46=readprobe('x46/project.py')['project']
m=readprobe('motion-m54/check.py')
old_path=sys.path[:]
previous=sys.modules.pop('check',None)
try:
    x48=readprobe('x48/pair.py')['pair']
finally:
    sys.path[:]=old_path
    sys.modules.pop('check',None)
    if previous is not None:sys.modules['check']=previous
def number(x):return struct.unpack('<f',struct.pack('<I',int(x,16)))[0]
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def word(x):
    assert re.fullmatch('[0-9a-f]{8}',x),x
    y=number(x)
    assert math.isfinite(y)
    return y
def triple(x):
    v=[word(y)for y in x.split(',')]
    assert len(v)==3
    return v
def event(lines,start,names):
    hits=[(i,s)for i,s in enumerate(lines,1) if start in s]
    assert len(hits)==1,(start,len(hits))
    i,line=hits[0]
    assert line.startswith(start)
    fields=line[len(start):].split()
    assert [v.split('=')[0] for v in fields]==names.split(),(start,fields)
    data={x.split('=')[0]:x.split('=',1)[1] for x in fields}
    assert len(data)==len(fields)
    return {'line':i,**data}
def integer(data,fields):
    for k in fields.split():
        assert re.fullmatch(r'-?(0|[1-9]\d*)',data[k]),k
        data[k]=int(data[k])
    return data
def body(lines,key,fields,extra=''):
    keys='h '+fields+' grant'
    d=event(lines,'[E0659] '+key+' ',keys)
    integer(d,' '.join(k for k in keys.split()if k not in extra.split()))
    assert d['h']==1150 and not d['grant']
    return d
def projection(raw,digest):
    assert hashlib.sha256(raw).hexdigest()==digest
    lines=raw.decode('utf-8','replace').splitlines()
    z=x42(lines,178,1150)
    sparse=x46(raw,178,1150,digest)
    assert sparse['x42']==z and not sparse['executable'] and not sparse['reserved']
    assert sparse['authorization']=='none' and sparse['think']=='unobserved'
    assert z['start']==dict(slot=178,p=1100,h=1150,f=19,epoch=1,session=1,grant=0)
    assert z['observed'] and z['seal_equal'] and not z['differences']
    assert z['route']['outer']==178 and z['route']['role']==1 and z['route']['prior']==0
    assert z['before']['event']==-1 and z['before']['init']==101
    assert z['m48_status']==7 and z['m48_valid']==1
    assert sparse['trace']=='partial_input'
    owner=x48(raw,digest)
    assert owner['result']=='empty_at_both' and owner['before']['next']==owner['after']['next']==1
    assert not owner['grant']
    # This build emits the ENGINE banners, not the optional GAME banners.
    # Require those plus the R77 and X42 interval in the same raw console.
    def unique(prefix):
        a=[i for i,line in enumerate(lines,1) if prefix in line]
        assert len(a)==1 and lines[a[0]-1].startswith(prefix),prefix
        return a[0]
    bounds=[unique(k)for k in ('------ Server Initialization ------','[GSC R77] started at game time ',
        '[X42] start ','[X48] n=1 ','[M48','[X42] sample slot=178 n=0 ','[X42] finish ','----- Server Shutdown -----')]
    assert all(x<y for x,y in zip(bounds,bounds[1:]))
    assert lines[bounds[1]-1]=='[GSC R77] started at game time 1150ms'
    assert m['OPEN'] not in raw and m['CLOSE'] not in raw
    item=m['parse'](raw.splitlines()[bounds[4]-1])
    orientation=dict(checked=1,sha256=digest,grant=0,init=dict(line=bounds[4],**m['verify'](item)),bounds=bounds)
    u=orientation['init']
    assert orientation['checked']==1 and u['prev']==1100 and u['frame']==19 and u['ai']==1
    row=m['parse'](raw.splitlines()[u['line']-1])
    seal=z['after']
    assert (row['epoch'],row['gen'],row['serial'])==(seal['epoch'],seal['alloc'],seal['actor'])
    assert row['role']==z['route']['role'] and row['valid']==1 and row['status']==7
    assert row['handle']>=0 and row['mod']>=0 and row['stamp']>0
    assert len([s for s in lines if '[E0659]' in s])==5
    see=vision(lines)
    assert see['actor']['serial']==row['serial']
    assert row['world']==int(see['words']['angles'].split(',')[1],16)
    assert see['values']['ps']==see['values']['target']
    assert see['result']['score']==-2147483647 and see['result']['delayed']==1
    keys=['X42] start','X48] n=0','X48] n=1','M48] t=','E0659] actor','E0659] plan','E0659] input',
          'E0659] result','E0659] held','X42] sample slot=178 n=0','X42] sample slot=178 n=1','X42] route','X42] finish']
    sequence=[i for i,s in enumerate(lines,1) if s.startswith(('[X42]','[X48]','[M48]','[E0659]'))]
    assert len(sequence)==len(keys)
    assert all(lines[n-1].startswith('['+key)for n,key in zip(sequence,keys))
    assert sequence[3]==u['line'] and sequence[4]==see['actor']['line']
    assert sequence[8]==see['held']['line']
    return dict(x42=z,x46=sparse,x48=owner,orientation=orientation,orientation_words=row,vision=see,
                output_order=keys,output_lines=sequence,grant=0,dispatch=False)
def vision(lines):
    a=body(lines,'actor','slot serial team count queries tag registry')
    p=body(lines,'plan','slot gen serial life team known enemy favorite goal deadline frame done open models cached')
    t=body(lines,'input','body angles base yawbase target ps height lean yaw fov limit threshold',
        'body angles target ps height lean yaw fov limit threshold')
    o=body(lines,'result','eye forward end fog issued queries observed visible stamp chosen score delayed',
        'eye forward end fog')
    u=body(lines,'held','f slot start rc after checks miss')
    assert [a[k] for k in ('slot','serial','team','count')]==[178,1,1,1]
    assert [p[k] for k in ('slot','gen','serial','life','team','known')]==[0,1,2,1,2,1]
    assert p['models']==6 and not any(p[k]for k in 'enemy favorite goal frame done open cached'.split())
    assert p['deadline']==0 or p['deadline']>1150
    assert t['base']==t['yawbase']==1
    assert a['line']<p['line']<t['line']<o['line']<u['line']
    assert [u[k] for k in ('f','slot','start','rc','after','miss')]==[19,178,1,1,1,0] and u['checks']>3
    v={k:triple(t[k]) for k in ('body','angles','target','ps')}
    v.update({k:word(t[k]) for k in ('height','lean','yaw','fov','limit','threshold')})
    v.update({k:triple(o[k]) for k in ('eye','forward','end')})
    v['fog']=word(o['fog'])
    assert v['lean']==0 and v['forward'][2]==0 and 0<v['fov']<=1
    assert abs(sum(x*x for x in v['forward'])-1)<1e-5
    assert v['end']==v['target'][:2]+[f32(v['target'][2]+v['height'])]
    x,y,z=[end-eye for end,eye in zip(v['end'],v['eye'])]
    sq=f32((z*f32(z)+f32(y)*f32(y))+f32(x)*f32(x))
    dot=(f32(z)*v['forward'][2]+f32(y)*v['forward'][1])+f32(x)*v['forward'][0]
    assert 0<sq<v['limit']<v['fog'] and dot<0
    assert o['issued']==0 and o['queries']==o['observed']==a['queries']
    assert o['stamp']==1150 and v['threshold']>0 and not o['visible'] and not o['chosen']
    return dict(actor=a,plan=p,words=t,result=o,held=u,values=v,distance_squared=sq,dot=dot,
        trace_required=False,authority=False)
