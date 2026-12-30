"""Check one epoch of M24 evidence. No gameplay or runtime authorization."""
from pathlib import Path
import json,re,sys

U=0xffffffff

def require(test):
    if not test:
        raise ValueError('incomplete or inconsistent M24 capture')

def checksum(rows):
    v=2166136261
    for row in rows:
        for x in row:
            v=((v^x)*16777619)&U
    return v

def assess(h,rows):
    phase,epoch,frame,tick,subject,life,n=h
    require(phase in (0,1) and 0<epoch<2**64 and 0<=tick<=U and 0<=frame<=U and n==len(rows))
    require(0<n<=36 and [r[0] for r in rows]==sorted({r[0] for r in rows}) and rows[-1][0]<36)
    require(len({r[2] for r in rows})==n and all(r[2]<2046 and r[3] and (r[4] or r[5]) for r in rows))
    actors=[r for r in rows if r[1]!=U]
    players=[r for r in rows if r[1]==U]
    require(len({r[1] for r in actors})==len(actors) and all(r[1]<32 for r in actors))
    require(len(players)<=1 and (not players or (players[0][2]==0 and players[0][9] in (0,4))))
    require(life==(0 if not players else 1+bool(players[0][9]&4)))
    me=next((r for r in actors if r[0]==subject),None)
    require(me is not None)
    a=['unknown:11d0']
    s=['unknown:11d0','unknown:770']
    if life!=2:
        s.append('player-absent' if not life else 'player-unverified')
    if me[22] in (1,7):
        s.append('unknown:77c')
    signals=[]
    for r in rows:
        f=r[9]
        tag=str(r[2])+':'
        cur,tr=r[10:13],r[13:16]
        if cur!=tr:
            s.append(tag+'trajectory-split')
        if r[1]==U:
            if f&4 and cur!=r[16:19]:
                s.append(tag+'ps-split')
            continue
        require(f&~123==0 and f&96!=96)
        if f&3!=3 or r[43]!=r[46] or cur!=r[16:19]:
            a.append(tag+'physical-owner')
            s.append(tag+'physical-owner')
        if f&2 and tr!=r[19:22]:
            s.append(tag+'native-tr-split')
        if not f&96:
            s.append(tag+'778-stale')
        if f&64:
            require(any(t[2]==r[39] for t in actors))
        if f&25!=25:
            s.append(tag+'contact-unknown')
        if f&9==9 and r[31]==me[2] and r!=me:
            signals.append(r[2])
    return dict(phase=phase,epoch=epoch,frame=frame,tick=tick,owner=me[:6],
                actors=len(actors),sentients=n,player=life,peer_hits_on_self=signals,
                blocked53330=a,blocked53500=s,rows=rows)

def parse(text):
    blocks=[]
    pending=None
    for line in text.splitlines():
        if '[M24 ' not in line:
            continue
        marker,_,payload=line[line.index('[M24 '):].partition('] ')
        words=payload.split()
        if marker=='[M24 H':
            require(pending is None and len(words)==7)
            pending=list(map(int,words))
            rows=[]
        elif marker=='[M24 R':
            require(pending is not None and len(words)==48 and len(rows)<36)
            require(all(re.fullmatch('[0-9a-f]{1,8}',x) for x in words))
            rows.append([int(x,16) for x in words])
        elif marker=='[M24 E':
            require(pending is not None and words==[format(checksum(rows),'x')])
            blocks.append(assess(pending,rows))
            pending=None
        elif marker=='[M24 X':
            raise ValueError('M24 refused phase and code '+payload)
        else:
            require(False)
    require(pending is None and 1<=len(blocks)<=2)
    require([b['phase'] for b in blocks]==list(range(len(blocks))))
    if len(blocks)==2:
        x,y=blocks
        require(x['epoch']==y['epoch'] and x['owner']==y['owner'])
        require(x['frame']<=y['frame'] and x['tick']<=y['tick'])
    return blocks

def test():
    source=Path(__file__).with_name('observer.inc').read_text()
    require(source.count('%x')==49)
    require([int(i) for i in re.findall(r'r\[(\d+)\]',source.split('G_Printf("[M24 R]')[1])]==list(range(48)))
    require(source.count('M24Capture(&first,')==2 and 'memcmp(&z,&repeat,sizeof(z))' in source)
    require('G_Printf' not in source.split('static void M24Read')[0])
    def make(phase,rows):
        payload='\n'.join('[M24 R] '+' '.join(format(v,'x') for v in r) for r in rows)
        pl=next((r for r in rows if r[1]==U),None)
        life=0 if not pl else 1+bool(pl[9]&4)
        return f'[M24 H] {phase} 12 3 400 1 {life} {len(rows)}\n{payload}\n[M24 E] {checksum(rows):x}\n'
    p=[0,U,0,3,7,0,1,1,0,4]+[0]*38
    a=[1,0,4,2,1,0,1,1,0,59]+[0]*38
    b=[2,1,7,2,2,0,1,1,0,59]+[0]*38
    b[31]=4
    first=make(0,[p,a,b])
    second=make(1,[p,a,b])
    ok=parse(first+second)
    require(len(ok)==2 and ok[1]['peer_hits_on_self']==[7] and ok[0]['blocked53330']==['unknown:11d0'])
    require('player-absent' in parse(make(0,[a,b]))[0]['blocked53500'])
    p[9]=0
    b[13]=3
    split=parse(make(0,[p,a,b]))[0]['blocked53500']
    require('player-unverified' in split and '7:trajectory-split' in split)
    c=a.copy()
    c[3]+=1
    for bad in (first[:-5],first.replace('ffffffff','fffffffe'),first+first,second,
                first+make(1,[c,b]),make(0,[a,a]),'[M24 X] 0 4',first.replace(' 2 3\n',' 1 3\n')):
        try:
            parse(bad)
        except ValueError:
            continue
        raise AssertionError('bad packet accepted')
    print('M24 two phases, contact, missing player, stale player, split and 8 refusals OK')

if __name__=='__main__':
    if len(sys.argv)==1:
        test()
    else:
        print(json.dumps(parse(Path(sys.argv[1]).read_text(errors='replace'))))
