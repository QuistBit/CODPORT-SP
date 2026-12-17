"""Bind two M24 snapshots and the M20/M22 input to observed owner, frame and clocks."""
import hashlib,math,struct,runpy,re
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
m20=runpy.run_path(str(here/'motion-m20/observer.py'))
m24=runpy.run_path(str(here/'motion-m24/verify.py'))
def scalar(v):
    x=struct.unpack('<f',struct.pack('<I',v))[0]
    assert math.isfinite(x)
    return x
def vec(v):return [scalar(n) for n in v]
def parse(lines,label,keys):
    prefix='['+label+'] '
    (index,line),=[(i,x)for i,x in enumerate(lines,1) if ('['+label+']') in x]
    assert line.startswith(prefix)
    values=line[len(prefix):].split(' ')
    row=dict(t.split('=') for t in values)
    assert list(row)==keys.split() and len(row)==len(values)
    return dict(line=index,**{k:int(v) if k!='status' else v for k,v in row.items()})
def verify(raw):
    text=raw.decode('latin1')
    lines=text.splitlines()
    def positions(token):
        return [i for i,x in enumerate(lines,1) if x.startswith('['+token+']')]
    gate=parse(lines,'E0653 GATE','t slot lease actor initial target task enabled dobj count desc skipped tagBusy entries current full models eye tick heading used graph pubGraph tree pubTree owner recordTime end outside')
    sight=parse(lines,'M22','t slot status detail phase eye sample issued rc hit complete chosen queries')
    early=m20['parse'](text)
    phases=m24['parse'](text)
    start,pop=phases
    h=early['header']
    assert [r['tick'] for r in phases]==[1200,24750] and [r['frame'] for r in phases]==[20,491]
    assert h['game']==start['frame'] and h['time']==start['tick']==gate['t']==sight['t']
    assert start['epoch']==pop['epoch']==h['epoch']==1
    assert start['owner']==pop['owner']==[h['sent'],h['actor'],h['slot'],h['birth'],h['serial'],0]
    assert h['slot']==sight['slot']==gate['slot']==178 and h['serial']==gate['lease']==1
    assert h['actor']==gate['actor'] and gate['end']==1
    first,last=positions('M24 H')
    done,closed=positions('M24 E')
    assert first<done<gate['line']<positions('M20 H')[0]<positions('M20 M')[-1]<sight['line']<last<closed
    assert closed<positions('E0649 STATE')[0]<positions('E0649 REFUSE')[0]
    assert sight['complete'] in (0,1) and bool(sight['complete'])==(sight['status']=='conditional')
    if not sight['complete']:assert not sight['chosen']
    if sight['issued']:assert sight['sample'] and sight['eye'] in (1,2)
    if sight['complete'] and sight['issued']:assert sight['rc']==1 and sight['hit']>=-1
    assert (gate['initial'],gate['target'],gate['task'],gate['enabled'],gate['dobj'])==(0,1,1,0,1)
    assert (gate['count'],gate['desc'],gate['skipped'],gate['tagBusy'])==(6,6,0,0)
    assert gate['entries']==gate['current']==gate['full']==2 and gate['models']==gate['eye']==gate['heading']==0
    assert gate['owner']==gate['used']==gate['outside']==1
    assert gate['graph']==gate['pubGraph']==5 and gate['tree']==gate['pubTree']==2
    assert sight['status']=='no-published-composition' and sight['sample']==1
    assert not any(sight[k]for k in ('detail','phase','eye','issued','rc','hit','complete','chosen','queries'))
    assert m20['preview'](early)=='needs live sight owner'
    assert len(early['members'])==len(start['rows'])
    for a,b in zip(early['members'],start['rows']):
        assert [a['index'],a['slot'],a['birth'],a['serial'],a['active'],a['team'],a['linked']]==[b[0],b[2],b[3],b[4]|(b[5]<<32),b[6],b[7],b[46]]
        assert a['kind']==1+(b[1]==0xffffffff) and [a[k]for k in 'xyz']==b[10:13]
    summaries=[]
    for phase in phases:
        own,=[r for r in phase['rows'] if r[:6]==phase['owner']]
        origin=vec(own[10:13])
        peers=[]
        for r in phase['rows']:
            if r==own:continue
            tr=vec(r[13:16])
            cur=vec(r[10:13])
            def distance(v):
                return [math.hypot(*(v[k]-origin[k] for k in (0,1))),abs(v[2]-origin[2])]
            peers.append(dict(slot=r[2],team=r[7],actor=r[1]!=0xffffffff,current=cur,trBase=tr,
                              current_xy_abs_z=distance(cur),trajectory_xy_abs_z=distance(tr)))
        summaries.append(dict(t=phase['tick'],origin=origin,team=own[7],flags=own[9],category=own[22],
                              interval=scalar(own[23]),personal=scalar(own[24]),near=own[25],peers=peers))
    return dict(gate=gate,visibility=sight,first=early,preview=m20['preview'](early),snapshots=phases,
                distances=summaries,think_executed=False,decision_published=False)
