from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0534')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session','g_cod1_entity_host','g_client','g_spawn'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==55
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
from collections import Counter
import struct
h=w/'candidate-src/src/game/gsc_host'
def observe(src,old,new):
    assert src.count(old)==1,old
    return src.replace(old,new,1)
host=observe((h/'g_cod1_entity_host.c').read_text(),'"g_cod1_actor_spawn_factory.inc"','"observed.inc"')
put('host.inc',host.encode())
obs=(h/'g_cod1_actor_spawn_factory.inc').read_text()
s='if(!ActorFactoryTarget(&q,&request.targetname,error,cap))return 0;'
obs=observe(obs,s,s+'\n ObserveName(&request.targetname);')
obs=observe(obs,'int n=slots[i];','int n=slots[i];ObserveSlot(n);')
obs='static void ObserveName(const cod1NativeStaticText_t*);\nstatic void ObserveSlot(int);\n'+obs
put('observed.inc',obs.encode())
rows=json.loads((w/'ORIGINAL.json').read_bytes())['rows']
lines=['''typedef struct {
  const char *cmd,*target;
  int original,fault,frames,decision,forced,argc,disable,count,previous,pm,hp,clear;
  int factory,area,inspection,visited[3],range,sight,reason;
  int members_n,members[3];float origin[3],viewer[3];
  unsigned fog,mins[3],maxs[3],samples[11][3];
} Sample;
#ifndef ONLY_TYPES
static const Sample samples[]={''']
def fmt(x):
    if isinstance(x,list):return '{'+(','.join(map(fmt,x)) or '0')+'}'
    if isinstance(x,str):return json.dumps(x)
    if x is None:return 'NULL'
    if isinstance(x,float):return str(x)+'f'
    if x==-2147483648:return '(-2147483647-1)'
    if x>2147483647:return str(x)+'u'
    return str(x)
def argument(r):
    if r['argc']==0:return ''
    if r['argc']==2:return '1,2'
    k=r['kind'];x=r['raw']
    if k==0:return 'undefined'
    if k==1:return json.dumps(['alpha','','Alt_Name'][x])
    if k==4:
        v=struct.unpack('<f',struct.pack('<I',x))[0]
        # Reconstruct a compact decimal literal of the same original float.
        for digits in range(10):
            literal=f'{v:.{digits}f}'
            if '.' not in literal:literal+='.0'
            if struct.unpack('<I',struct.pack('<f',float(literal)))[0]==x:return literal
        raise AssertionError(x)
    if k==5:return fmt(x)
    if k==3:return '('+', '.join(map(str,x))+')'
    raise AssertionError(k)
def slot(n):return {0:0,17:145,18:146}[n]
def plan(i,r,frames=0,fault=0):
    order=r['order']
    method='stalingradspawn' if r['forced'] else 'dospawn'
    prefix='wait 0.05;' if frames else ''
    call='s '+method+'('+argument(r)+')'
    code='main(){s=getent("other","targetname");'+prefix+'v='+call+';if(isdefined(v)){print("born");}else{print("null");} wait 0.05;}'
    reason=1 if 'disable'in order else 2 if 'occupied'in order else 3 if 'visible'in order else 0
    bounds=r.get('bounds',[])
    decision=['undefined','allocation-entry','getter'].index(r['decision'])
    item=[code,r.get('target'),i,fault,frames,decision]+[r[k]for k in 'forced argc disable count previous pm hp clear'.split()]
    item+=[int('factory'in order),int('area'in order),len(r['visited']),list(map(slot,r['visited'])),int('range'in order),
           len(r['probes']),reason,len(r['members']),list(map(slot,r['members'])),r['origin'],r['viewer'],r['fog'],
           bounds[:3],bounds[3:],r['probes']]
    lines.append(fmt(item)+',')
used=[];skips=Counter()
for i,r in enumerate(rows):
    if r['bad']:skips['receiver']+=1;continue
    if r['argc']==1 and r['kind']==2:skips['localized']+=1;continue
    if r['initial']!=0 and 'initial'in r['order']:skips['initial']+=1;continue
    if 0 in r['visited'] and r['pm']not in (0,2,4):skips['other-pm']+=1;continue
    plan(i,r);used.append(i)
for d in ('getter','undefined','allocation-entry'):
    for forced in (0,1):
        a=next(i for i in used if rows[i]['decision']==d and rows[i]['forced']==forced)
        plan(a,rows[a],2)
for reason in ('occupied','visible','disable'):
    a=next(i for i in used if reason in rows[i]['order']);plan(a,rows[a],2)
i=next(i for i in used if 'visible'in rows[i]['order']and not rows[i]['members']and len(rows[i]['probes'])==5)
for f in range(1,27):
    plan(i,rows[i],2 if f%2 else 0,f)
lines+=['};','#define SAMPLE_COUNT (sizeof(samples)/sizeof(*samples))','#endif']
put('samples.inc',('\n'.join(lines)+'\n').encode())
if __name__!='verify':
    print(len(used),skips,Counter(rows[i]['decision']for i in used),len(lines)-4)
