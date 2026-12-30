"""Verify the issued commands, observed route and their per-sequence snapshots."""
from pathlib import Path
import collections,hashlib,json,re
if not __debug__:raise RuntimeError('checks required')
def route(lines,actions):
    command={}
    for i,f in enumerate(actions,1):
        assert f.name==f'step{i:04d}.bin'
        m=re.fullmatch(rb'([PCNTWYHULRDFBASJVXQMlrud])(\d{3})\n',f.read_bytes())
        assert m
        a,dt=m[1].decode(),int(m[2])*10
        assert (dt==0 if a in 'PCNTWYH' else 20<=dt<=3000)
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
    inventory=group(r'^\[E0337 INVENTORY\] (sample|release) seq=(?P<seq>\d+) snap=(\d+) owned=(\d+) clip=(-?\d+) reserve=(-?\d+) slots=(\d+),(\d+) selected=(\d+) predicted=(\d+) command=(\d+) autoswitch=(\d+)')
    assert set(inventory)==set(route) and sorted(command)==list(range(1,len(actions)+1))
    poses={}
    for k,(row,m) in route.items():
        j,t=stance[k]
        i,g=player[k]
        ii,inv=inventory[k]
        assert i<ii<j and inv[1]==m[1] and inv[3]==m[4]
        assert i<j<row and t[1]==m[1]==g[1]==('sample'if command[k][0]=='P'else'release')
        assert m[4]==t[3]==g[3] and t[7]==g[11]
        assert int(m[4])%50==0
        poses[k]=dict(seq=k,line=row,tick=int(m[4]),time=int(m[3]),cmd=int(m[5]),xyz=list(map(float,m[6].split())),
            stance=t[4],flags=int(t[5],16),ground=int(t[6]),weapon=int(g[4]),state=int(g[5]),clip=int(g[6]),
            reserve=int(g[7]),hint=int(g[8]),value=int(g[9]),events=int(g[10]),height=int(g[11]),
            inventory=dict(zip(('owned','clip','reserve','slot1','slot2','selected','predicted','command','autoswitch'),map(int,inv.groups()[3:]),strict=True)))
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
    stand=shifts[-1]['seq']
    ladder=next(k for k in command if k>stand and command[k]==('F',1950))
    climb=next(k for k in command if k>ladder and command[k][0]!='P')
    assert command[climb]==('F',1100)
    for k,(i,m)in press.items():
        a,delta=command[k]
        assert (m[3],int(m[4]))==(a,delta) and poses[k]['line']>i and poses[k]['time']>=int(m[2])+delta
        if a=='J' or (a=='F' and k in [ladder,climb]):
            ok=next(v for v in answered(k)if v['cmd']>=poses[k]['time']+60)
            key[k]=dict(seq=k,action=a,duration=delta,release=poses[k],confirmed=ok)
    assert [z['duration']for z in key.values()]==[710,710,740,1950,1100]
    for v,y in zip(list(key.values())[:3],[-4120,-4295,-4505]):assert v['confirmed']['xyz'][1]<y
    assert (key[ladder]['confirmed']['flags']&4 or key[ladder]['confirmed']['xyz'][2]>85) and key[climb]['confirmed']['xyz'][2]>85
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
    assert phases[-1]['state']==[3,3,3,3,3,4]
    first,second=[i for i,(tag,_)in command.items()if tag=='V']
    assert command[first]==command[second]==('V',160)
    assert arrival['seq']<first<second
    assert (poses[first-1]['hint'],poses[first-1]['value'],poses[first-1]['weapon'])==(26,73,0)
    assert poses[second-1]['hint'] in (26,27)
    assert [obj[first-1][k]for k in (5,6)]==[4,1]
    pickups=[]
    def armed(v):
        inv=v['inventory']
        return inv['owned']==1 and inv['selected']==inv['predicted']==inv['command']==v['weapon']==36 and (
              inv['clip'],inv['reserve'])==(v['clip'],v['reserve'])
    for k,target,reserve,event in ((first,171,75,'got1carbine'),(second,152,165,'got2carbine')):
        confirm=next(p for p in answered(k)if armed(p) and (p['clip'],p['reserve'])==(15,reserve))
        start=press[k][0]
        hits=[i for i,l in enumerate(lines,1) if start<i<confirm['line'] and re.match(
                r'^\[CoD1 R90 USE\] selected: native pickup .* selected='+str(target)+r'\s*$',l)]
        script,=[i for i,l in enumerate(lines,1) if re.fullmatch(r'z:\s+'+event+r'\s*',l)]
        assert len(hits)==1 and hits[0]<script<confirm['line']
        pickups.append(dict(before=poses[k-1],press=start,selected_line=hits[0],item=target,
            event=event,script_line=script,release=poses[k],confirmed=confirm))
    chosen=[k for k in command if command[k][0] in 'MXQ']
    assert command[chosen[0]]==('M',120) and chosen[0]>second
    rounds=[]
    reloads=[]
    assert all(armed(v)for k,v in poses.items() if k>=chosen[0]-1)
    for k in chosen[1:]:
        before,release=poses[k-1],poses[k]
        assert command[k-1]==('P',0)
        if command[k]==('X',110):
            assert before['state']==0 and before['clip']>0
            spent=next(p for p in answered(k)if p['clip']==before['clip']-1 and p['reserve']==before['reserve'])
            rounds.append(dict(seq=k,press=press[k][0],release=release['tick'],before=before['clip'],
                reserve=before['reserve'],confirmed=spent['seq'],tick=spent['tick'],after=spent['clip']))
        else:
            assert command[k]==('Q',180)
            refill=next(p for p in answered(k)if p['clip']>before['clip'] and p['reserve']<before['reserve'])
            assert refill['clip']+refill['reserve']==before['clip']+before['reserve']
            reloads.append(dict(seq=k,press=press[k][0],before=before,release=release,confirmed=refill))
    assert 6<len(rounds)<=30 and reloads and rounds[5]['seq']<reloads[0]['seq']<rounds[6]['seq']
    last=poses[len(command)]
    assert last['clip']+last['reserve']+len(rounds)==180
    assert command[last['seq']]==('P',0) and phases[-1]['seq']>chosen[0]
    return dict(counts=dict(collections.Counter(a for a,d in command.values())),samples=len(poses)-len(press),
          press=len(press),triplets=len(poses),objective_rows=len(obj),phases=phases,transitions=shifts,
          obstacles=list(key.values()),course_complete=arrival,pickups=pickups,ads=poses[chosen[0]],rounds=rounds,reloads=reloads,final=last,
          roles_sha256=hashlib.sha256(json.dumps(poses,sort_keys=True).encode()).hexdigest())
