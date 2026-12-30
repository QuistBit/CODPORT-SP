"""Verify the placed tick independently of the first MAP controller visit."""
from collections import defaultdict
import re,struct,math
def f(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def unpack(t):return struct.unpack('<f',struct.pack('<I',int(t,16)))[0]
def pt(s):
    v=[unpack(x) for x in s.split(',')]
    assert len(v)==3 and all(math.isfinite(x)and abs(x)<=131072 for x in v)
    return v
def check(raw):
    rows=defaultdict(list)
    seq=[]
    for n,line in enumerate(raw.decode('latin1').splitlines(),1):
        m=re.fullmatch(r'\[(E0656 [^]]+|M37|M38)\] (.*)',line)
        if not m:continue
        name=m[1].split(' ')[-1]
        tokens=[x.split('=',1) for x in m[2].split()]
        assert all(len(q)==2 for q in tokens)
        fields=dict(tokens)
        assert len(tokens)==len(fields) and 'line' not in fields
        rows[name].append(dict(line=n,**fields))
        seq.append(name)
    def one(name):
        assert len(rows[name])==1,name
        return rows[name][0]
    def need(row,/,**expected):
        for k,v in expected.items():assert row.get(k)==str(v),(row,k,v)
        assert set(row)==set(expected)|{'line'},(set(row)^set(expected),row['line'])
    def rel(tag):
        hits=[k for k,s in enumerate(raw.splitlines(),1) if s.startswith(tag)]
        assert len(hits)==1,(tag,hits)
        return hits[0]
    assert seq==('frame M37 frame M37 frame foliage foliage foliage foliage foliage session '
                 'roster roster roster roster M38 tail physics angles goal look clock pose M37 frame M37 M37 pair').split(),seq
    for at,v in enumerate(rows['frame'],1):
        need(v,t=1150,slot=178,at=at,entities=1,outer=178,entity=178,time=1150,script=0,
             use=1,type=0,client=0,parent=0,health=1,inactive=0,think='0,0',ai='521,1,1',gravity='494,1,44480000,800')
    assert unpack('44480000')==800
    for at,v in enumerate(rows['M37'],1):
        need(v,t=1150,frame=19,slot=178,epoch=1,gen=1,serial=1,at=at,seen=format((1<<(at+1))-2,'x'),
             prior='18,1,0',mark='19,1,0',same=1,valid=1,counts='-1,-1,-1,-1',due=1150,
             handler=2,ai=1,next=0,task=101,queue=0,open=int(at<4))
    for k,(v,n)in enumerate(zip(rows['foliage'],[40,180,1500,500,500])):
        need(v,t=1150,slot=178,at=k,handle=467+k,mod=1,value=n)
    session=one('session')
    need(session,t=1150,prev=1100,game=19,slot=178,at=3,id=1,snapshot=1,same=1,state=3,busy=0,error=0,
         resources='1,1',threads=307,origin=1150,last=1150,logical=0,view=1,host=0,bucket=0,open=0,generation=0,twice=1)
    assert int(session['prev'])-int(session['origin'])==-50
    players=[]
    ids=[(1,0,178,1,'43690000,448ce000,40abc3e0'),(2,4294967295,0,1,'c4838000,c2880000,c336df58'),
         (1,1,536,50,'c4760000,45964000,c1bf0000'),(1,2,537,1,'c478c000,459ab000,c1bf0000')]
    for j,(role,index,ent,gen,pos) in enumerate(ids):
        need(rows['roster'][j],slot=178,si=j,role=role,index=index,entity=ent,epoch=1,gen=gen,serial=j+1,team=role,pos=pos)
        coords=pt(pos)
        x,y,z=[f(a-b) for a,b in zip(coords,pt(ids[0][4]))]
        players.append(dict(entity=ent,origin=coords,serial=j+1,xy2=f(y*y+x*x),dz=z))
    p2=players[1]['xy2']
    min2=min(x['xy2']for x in players[2:])
    assert min(p2,min2)>=1406.25 and min2>=900
    need(one('M38'),t=1150,frame=19,slot=178,serial=1,mask=7,roster=4,life=1,playerXY2=int(p2),minActorXY2=int(min2),
         far=1,noNear=1,possibleReverse=6,ground=2046,hit=2047,count=0,flags=28000,path=0,mode=1,alt=0,shortInputs=1,grant=0)
    need(one('tail'),t=1150,slot=178,idx='0,0',counters='-1,-1',placed='1,1,1,1',entered=1,initialized=1,actor=0,invalid=0,
         selection=0,stack='4,4',touch=1,deadline=0,pending='0,1',obs=0)
    zero='00000000,00000000,00000000'
    need(one('physics'),slot=178,life='00000000,00000001,000000b2,00000032,00000000',turns=zero,ground='2046,1,1023',
         hit='2047,1',velocity=zero,request=zero,flags=28000,b='00000000,00000000,00000000,00000000,02820011')
    angles='00000000,42840000,00000000'
    pos=ids[0][4]
    need(one('angles'),slot=178,link='1,2',type=0,world=angles,tr=angles,native=angles,traj=angles,
         copy='4283fd60',desired='1,00000000',body=pos,base=pos)
    need(one('goal'),slot=178,xyz=pos,entity='0,0,0',nodes='0,0',yaw='42840000',tolerance='41a00000',
         radius='44000000',near=1,enemy='1,0,0,0')
    need(one('look'),slot=178,row=1,ready=1,active=0,yaw='00000000',stamp=1150,limits='42b40000,42b40000',clock='1,1,1150')
    need(one('clock'),t=1150,slot=178,selected=1,scripted=1,open=0,done=0,poison=0,count=0,note=0,tick=1150,
         game=19,frame=0,lease=1,identity='1,1',record='1,1150',graph='3,3',tree='2,2',owner=1)
    need(one('pose'),slot=178,ok='1,1',equal=1,nodes='2,2',leaves='0,0',first='0,4',weights='3f800000,3f800000',
         models='6,6',skipped=0,scan=1,count=1,next=1,player=1,serial=2,life=1,f0=0)
    need(one('pair'),slot=178,serial=1,t='1150,1200',game='19,20',identity=1,life=1,actor=1,
         **{'from':1},to=1,eye=1,clock=0,packet=1,composition=1,model=1,body=1,angle=1,
         player=0,ps=0,lean=1,height=1,vars=1,row=1,defaults=1)
    assert rel(b'[GSC R77] started at game time ')<rows['frame'][0]['line']<session['line']<rows['M37'][2]['line']
    assert rows['M37'][-1]['line']<one('pair')['line']<rel(b'[E0655 sample] ')
    assert rel(b'[E0655 clock] ')<rel(b'[M33 visit] ')<rel(b'[E0655 refused] ')
    return dict(order=seq,rows=dict(rows),participants=players,
                logical_previous_ms=-50,origin_ms=1150,first_positive_ms=1200,
                due_at_comparison=True,legacy_nextthink=0,native_due_cleared=False,handler_entered=False,
                first_eye_measured=False,player_pose_changed=True,dispatch_permission=False,clock_backdated=False)
