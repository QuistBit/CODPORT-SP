from pathlib import Path
import json,struct,hashlib
w=Path('build/native-game-runtime/iteration-0529')
raw=json.loads((w.parent/'iteration-0527/ORIGINAL.json').read_bytes())
ev=Path('docs/optimization/native-game-runtime/evidence')
def previous(i,f):
    p=ev/f'iteration-{i:04d}'/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(d).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return json.loads(d)
retail=previous(526,'ORIGINAL.json')
rows=retail['rows']
def put(n,data):
    if __name__=='verify':assert (w/n).read_bytes()==data
    else:(w/n).write_bytes(data)
tests=[];targets=[];skips={}
def formatv(i):
    f=struct.unpack('<f',struct.pack('<I',i))[0]
    v=str(f)
    assert 'e' not in v and len(v)<=17 and struct.pack('<f',float(v))==struct.pack('<I',i),v
    return v
def add(label,r,code=0,original=-1,method=1503,extra=False,who='level.a'):
    ordered=sorted(r['targets'],key=lambda t:t['index'])
    first=len(targets)
    player=bool(ordered and ordered[0]['index']==1 and ordered[0]['team']==2)
    for t in ordered:
        targets.append([t['index'],t['team'],t['time'],t['flags'],t['ignore'],t['activation'],t['position']])
    if code in (20,21):player=True
    success=code in (0,20,30,31,32,33,34,40,41)
    if code in (20,21):who='getent("player","targetname")'
    if code==22:who='getent("point","targetname")'
    if code==23:who='getent("other","targetname")'
    reply=r.get('result',0)
    kind=2 if r.get('undefined') else 1
    if code==30:reply=0
    if code in (31,32,33):reply=0x43290000 if code==31 else 0x4cbebc20
    if code in (34,40):reply=0x4cbebc20
    if code==41:reply=0
    name={1503:'GetClosestEnemySqDist',1502:'approxPathDist',1550:'getMotionAngle'}[method]
    suffix='5' if extra else ''
    if code==24:suffix='1/0'
    source='o='+who+';v=o '+name+'('+suffix+');'
    if success:
        if kind==2:source+='if(isdefined(v)){bad=1/0;}'
        else:source+='if(!isdefined(v)){bad=1/0;}if(v!='+formatv(reply)+'){bad=1/0;}'
    tests.append((label,source,original,code,method,r['team'],first,len(ordered),int(player),int(success),kind,reply,r['origin']))
for j,r in enumerate(rows):
    if r['team'] in (0,4):skips[j]='invalid or retiring owner';continue
    if len(r['targets'])>32 or (len(r['targets'])==32 and r['team']==2):
        skips[j]='more than 32 Actor owners without extra players';continue
    add('row%d'%j,r,original=j,extra=j%9==0)
clean=next(r for r in rows if r['team']==1 and len(r['targets'])==1 and r['targets'][0]['index']==2 and r['targets'][0]['time']==1 and r['result']==0x43290000)
person=next(r for r in rows if r['team']==1 and len(r['targets'])==1 and r['targets'][0]['index']==1 and r['targets'][0]['time']==1 and r['result']==0x43290000)
for k in range(1,17):
    add('fault%d'%k,person if k in (6,7,11) else clean,k)
add('self_player',rows[2],20)
add('absent_observer',rows[1],21)
add('ordinary',rows[1],22)
add('absent',rows[1],23)
add('evaluate_extra',clean,24)
add('empty_path',rows[1],30,method=1502)
add('path_owner',rows[1],25,method=1502)
add('motion_owner',rows[1],26,method=1550)
for k in range(31,35):add('reuse%d'%k,clean,k)
for k in range(35,48):add('change%d'%k,clean,k)
# Unchanged numerical witnesses are E0529. Retain all authority controls
# across the new Session frame, plus 8 representative successful calls.
subset={1,2,3,5,21,111,190,193}
tests=[t for t in tests if t[2]<0 or t[2]in subset]
assert len(tests)==49
def brace(x):
    if isinstance(x,(tuple,list)):return '{'+','.join(map(brace,x))+'}'
    if isinstance(x,int)and x>2147483647:return str(x)+'u'
    return json.dumps(x)
def array(typ,name,data):return 'static const '+typ+' '+name+'[]={\n'+',\n'.join(map(brace,data))+'};\n'
s='typedef struct {int index,team,stamp;unsigned flags;int ignore,activation;uint32_t xyz[3];} Target;\n'
s+=array('Target','series',targets)
s+='typedef struct {const char*name,*script;int row,fault,method,team,first,count,player,ok,kind;uint32_t value,xyz[3];} Sample;\n'
s+=array('Sample','samples',tests)
s+='#define SAMPLE_COUNT (sizeof(samples)/sizeof(samples[0]))\n'
put('samples.inc',s.encode())
s='typedef struct {uint32_t a[3],b[3],expected;} Numeric;\n'+array('Numeric','vectors',raw['numeric']['cases'])
put('vectors.inc',s.encode())
summary=dict(episodes=2*len(tests),matched=2*sum(t[2]>=0 for t in tests),negative=2*sum(not t[9] for t in tests),player=2*sum(t[8] for t in tests),skips=skips)
put('CASES.json',(json.dumps(dict(cases=[t[:1]+t[2:12]for t in tests],summary=summary),separators=(',',':'))+'\n').encode())
if __name__=='__main__':print(summary,len(targets))
