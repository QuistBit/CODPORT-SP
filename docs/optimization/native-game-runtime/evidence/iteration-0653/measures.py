"""Recheck one synchronous numerical projection and one later Entity owner."""
import struct,re,math
from collections import defaultdict
def f(x):return struct.unpack('<f',struct.pack('<f',float(x)))[0]
def bits(x):return struct.unpack('<I',struct.pack('<f',float(x)))[0]
def unpack(x):return struct.unpack('<f',struct.pack('<I',int(x,16)))[0]
def xyz(s):
    v=[f(x) for x in s.split(',')]
    assert len(v)==3 and all(math.isfinite(x)for x in v)
    return v
def check(raw):
    rows=defaultdict(list)
    seq=[]
    for n,line in enumerate(raw.decode('latin1').splitlines(),1):
        m=re.match(r'^\[((?:E0655|M31|M33) [^]]+)\] (.*)$',line)
        if not m:continue
        label=m[1].split(' ')[1]
        tokens=[x.split('=',1) for x in m[2].split()]
        record=dict(tokens)
        assert len(tokens)==len(record) and 'line' not in record
        seq.append(label)
        rows[label].append(dict(line=n,**record))
    def one(name):
        (r,)=rows[name]
        return r
    def need(row,**expected):
        for k,v in expected.items():assert row[k]==str(v),(row,k,v)
    assert seq==('pose body pose body sample eye rank suppression shadow result clock entity motion angles entity entity entity motion angles visit entry refused').split()
    for name in set(seq)-{'pose','body','entity','motion','angles'}:one(name)
    for post,(pose,body) in enumerate(zip(rows['pose'],rows['body'])):
        need(pose,t=1200,slot=178,post=post,native='0,0',graph='5,5',tree='2,2',live=2,ok='1,1',equal=1,nodes='2,2',leaves='0,0',first='0,4',weights='3f800000,3f800000')
        need(body,t=1200,slot=178,post=post,models='6,6',skipped=0,declared=110,entries=2+post,current=2+post,
             full=2+post,match=post,bones=110*post,head=32 if post else -1,cache='0,0,0')
    sample=one('sample')
    need(sample,t=1200,frame=20,slot=178,epoch=1,birth=1,serial=1,actor=0,si=0,target=0,tBirth=1,tSerial=2,ti=1,life=1,
         ok=1,same='1,1,1,1,1',poses='1,1,1',f0='0,0')
    eye,rank=one('eye'),one('rank')
    need(eye,slot=178,ps=1,lean=0,height=36)
    point,look,player,end,body=[xyz(eye[k])for k in ('eye','forward','player','end','body')]
    assert body==xyz('233,1127,5.36766052')
    assert player==xyz('-981.588501,-162.496033,-167.971283')
    assert end==player[:2]+[f(player[2]+float(eye['height']))]
    assert look[2]==0 and abs(sum(x*x for x in look)-1.)<2e-7
    assert point==xyz('232.110703,1125.00281,68.049408') and look==xyz('0.406680763,0.913570285,0')
    dx,dy,dz=[f(b-a)for a,b in zip(point,end)]
    dist2=f(((end[2]-point[2])*dz+dy*dy)+dx*dx)
    dot=(dz*look[2]+dy*look[1])+dx*look[0]
    fov,limit,fog,threshold=[f(rank[k]) for k in ('fov','far','fog','threshold')]
    assert math.isfinite(dist2) and 0<dist2<limit<fog and dot<0 and 0<fov<1 and threshold==.5
    assert fov==f(.01) and limit==67108864 and fog==154256400
    required=dot>=0 and dist2*fov*fov<=dot*dot
    need(rank,slot=178,issued=int(required),queries=0,previous=0,hit=0,stored=0,visible=0,value='00000000',
         stamp=1200,chosen=0,score=-2147483647,delayed=1,attackers=2)
    sp,view=one('suppression'),one('shadow')
    need(sp,t=1200,slot=178,si=0,wait=0,since='0,0,0,0',friendly='0,0,0,0',from58=0,post58=0,expired='f',changed=0)
    need(view,slot=178,target=0,ti=1,to58=0,old30=0,new30=0,passed=0,issued=0,flag78f=1,turret=0,peers=2,
         fx=format(512|16|8|4,'x'),conditionalStop=1,grant=0)
    need(one('result'),t=1200,slot=178,ok=1,held=1,reason='-')
    need(one('clock'),t=1200,slot=178,at=0,count=3,frame=1,taken=1,host=50,bucket=50,stable=1)
    for at,v in enumerate(rows['entity'],1):
        need(v,t=1200,slot=178,at=at,entities=1,outer=178,entity=178,time=1200,stale=0,handle=516,mod=1,ai=1,
             due=1150,handler=2,next=0,fn=0,route=0,phase=0)
    for at,m,a in zip((1,4),rows['motion'],rows['angles']):
        zero='00000000,00000000,00000000'
        need(m,t=1200,slot=178,at=at,init='1,1',cell120=1,cell134=0,velocity=zero,ground='2046,1,1023',
             request=zero,b16=0,b17=0,b27=0,hit=2047,b65=0,path=0,flags='28000')
        need(a,slot=178,at=at,yaw='42840000,42840000',native='42840000,42840000',copy='4283fd60',
             desired='1,00000000',goal='42840000')
        assert xyz(a['origin'])==xyz(a['trBase'])==body
        assert unpack(a['goal'])==66 and unpack(a['copy'])==int(66*65536/360)*360/65536
    need(one('visit'),t=1200,frame=20,epoch=1,slot=178,birth=1,serial=1,outer=178,visit=178,role=1,generation=1,
         prior='19,1,0',duplicate=0,pre=0,post=0,stable=1,aiKnown=0,grant=0)
    need(one('entry'),slot=178,role=1,active='0,0',init='0,1',aiOff=0,health=1,parent=4294967295,kind=11,
         flags='28000',cell10=10,due=1150,handler=2,route=0,phase=0,same=1)
    need(one('refused'),t=24800,frame=473,game=492,slot=178,serial=1,done=1,ready=-1,queued=0,entered=1,
         invalid=0,resumed=1,src=4,top=0,state=4,selection=3,due=1150)
    return dict(order=seq,rows=dict(rows),distance_squared=dist2,dot=dot,limit=limit,fog=fog,fov=fov,
         query_required=required,raw_yaw=unpack(a['goal']),angle_copy=unpack(a['copy']),
         sight_published=False,think_called=False,earliest_eligible_frame_known=False)
