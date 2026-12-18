"""Verify the issued commands, observed route and their per-sequence snapshots."""
from pathlib import Path
import collections,hashlib,json,re
if not __debug__:raise RuntimeError('checks required')
def route(lines,actions):
    command={}
    for i,f in enumerate(actions,1):
        assert f.name==f'step{i:04d}.bin'
        m=re.fullmatch(rb'([PCNTULRDFBASJVlrud])(\d{3})\n',f.read_bytes())
        assert m
        a,dt=m[1].decode(),int(m[2])*10
        assert (dt==0 if a in 'PCNT' else 20<=dt<=3000)
        command[i]=(a,dt)
    def group(pattern):
        out={}
        p=re.compile(pattern)
        for i,line in enumerate(lines,1):
            m=p.match(line)
            if not m:continue
            k=int(m['seq']);assert k not in out
            out[k]=(i,m)
        return out
    route=group(r'^\[E0330 ROUTE\] (sample|release) seq=(?P<seq>\d+) time=(\d+) snap=(\d+) cmd=(\d+) xyz=([^ ]+ [^ ]+ [^ ]+) eye=')
    stance=group(r'^\[E0334 STANCE\] (sample|release) seq=(?P<seq>\d+) snap=(\d+) mode=(\w+) flags=(\w+) ground=(\d+) viewheight=(-?\d+)')
    player=group(r'^\[E0335 PLAYER\] (sample|release) seq=(?P<seq>\d+) snap=(\d+) weapon=(\d+) state=(\d+) clip=(-?\d+) reserve=(-?\d+) hint=(\d+) value=(\d+) events=(\d+) viewheight=(-?\d+)')
    requests=group(r'^\[E0334 STANCE\] request seq=(?P<seq>\d+) time=(\d+) button=(\w+)')
    press=group(r'^\[E0330 ROUTE\] press seq=(?P<seq>\d+) time=(\d+) button=(\w+) duration=(\d+)')
    assert set(stance)==set(player)==set(route)=={k for k,(a,t)in command.items()if a not in 'CNT'}
    assert set(requests)=={k for k,(a,t)in command.items()if a in 'CNT'}
    assert set(press)=={k for k,(a,t)in command.items()if t}
    assert sorted(command)==list(range(1,427))
    poses={}
    for k,(row,m) in route.items():
        j,t=stance[k]
        i,g=player[k]
        assert i<j<row and t[1]==m[1]==g[1]==('sample'if command[k][0]=='P'else'release')
        assert m[4]==t[3]==g[3] and t[7]==g[11]
        assert int(m[4])%50==0
        poses[k]=dict(seq=k,line=row,tick=int(m[4]),time=int(m[3]),cmd=int(m[5]),xyz=list(map(float,m[6].split())),
            stance=t[4],flags=int(t[5],16),ground=int(t[6]),weapon=int(g[4]),state=int(g[5]),clip=int(g[6]),
            reserve=int(g[7]),hint=int(g[8]),value=int(g[9]),events=int(g[10]),height=int(g[11]))
    assert all(poses[k]['tick']<=poses[n]['tick'] for k,n in zip(list(poses),list(poses)[1:]))
    def answered(k):
        for index in range(k+1,len(command)+1):
            if command[index][0]!='P':break
            yield poses[index]
    shifts=[]
    for k,(i,m) in requests.items():
        assert command[k]==(m[3],0)
        desired={'C':'crouch','N':'prone','T':'stand'}[m[3]]
        ok=next(v for v in answered(k)if v['stance']==desired and v['line']>i)
        shifts.append(dict(action=m[3],seq=k,confirmed=ok))
    assert [z['action']for z in shifts]==list('CTNT')
    key={}
    for k,(i,m)in press.items():
        a,delta=command[k]
        assert (m[3],int(m[4]))==(a,delta) and poses[k]['line']>i and poses[k]['time']>=int(m[2])
        if a=='J' or (a=='F' and k in [279,281]):
            ok=next(v for v in answered(k)if v['cmd']>=poses[k]['time']+60)
            key[k]=dict(seq=k,action=a,duration=delta,release=poses[k],confirmed=ok)
    assert [z['duration']for z in key.values()]==[710,710,740,1950,1100]
    for v,y in zip(list(key.values())[:3],[-4120,-4295,-4505]):assert v['confirmed']['xyz'][1]<y
    assert key[279]['confirmed']['flags']&4 and key[281]['confirmed']['xyz'][2]>85
    assert any(v['xyz'][1]<-3785 and v['stance']=='crouch' for v in poses.values())
    assert any(v['xyz'][1]<-5400 and v['stance']=='prone' for v in poses.values())
    obj={}
    for i,line in enumerate(lines,1):
        m=re.match(r'^\[E0330 OBJ\] seq=(\d+) index=([1-6]) state=(\d+) ',line)
        if m:
            seq,index,state=map(int,m.groups())
            assert seq in poses and index not in obj.setdefault(seq,{})
            obj[seq][index]=state
    assert set(obj)==set(poses)
    phases=[]
    for k,data in obj.items():
        state=[data[i]for i in range(1,7)]
        if not phases or phases[-1]['state']!=state:phases.append(dict(seq=k,state=state,tick=poses[k]['tick']))
    arrival=next(x for x in phases if x['state'][3:5]==[3,4])
    assert arrival['seq']==284 and arrival['tick']==poses[284]['tick'] and phases[-1]['state']==[3,3,3,3,4,1]
    assert [i for i,(tag,_)in command.items()if tag=='V']==[425] and command[425]==('V',160)
    assert (poses[424]['hint'],poses[424]['value'],poses[424]['weapon'])==(26,73,0)
    for k in (425,426):assert (poses[k]['weapon'],poses[k]['clip'],poses[k]['reserve'])==(36,15,75)
    return dict(counts=dict(collections.Counter(a for a,d in command.values())),samples=len(poses)-len(press),
          press=len(press),triplets=len(poses),objective_rows=len(obj),phases=phases,transitions=shifts,
          obstacles=list(key.values()),course_complete=arrival,pickup=[poses[k] for k in (424,425,426)],
          roles_sha256=hashlib.sha256(json.dumps(poses,sort_keys=True).encode()).hexdigest())
