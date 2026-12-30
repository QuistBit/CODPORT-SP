from pathlib import Path
import struct,json
w=Path('build/native-game-runtime/iteration-0515')
source=json.loads((w/'ORIGINAL.json').read_bytes())['rows']
def val(r):
    return struct.unpack('<f' if r['tag']==4 else '<i',struct.pack('<I',r['bits']))[0]
def f(v):return struct.unpack('<I',struct.pack('<f',v))[0]
def literal(r):
    x=val(r)
    if r['tag']==5:return str(x)
    for sz in range(1,11):
        t=format(x,f'.{sz}f')
        if f(float(t))==r['bits']:return t
    raise AssertionError(r)
def statement(r):
    m=r['method'];values=[]
    if m=='shellshock':values.append(json.dumps(r['effect']))
    if m in ('setnormalhealth','shellshock'):values.append(literal(r))
    if r['argc']>len(values):values.append('undefined')
    assert len(values)==r['argc']
    return ('ratio=' if m=='getnormalhealth' else '')+('p' if r['client'] else 'a')+' '+m+'('+','.join(values)+');'
def decl(r):
    kind=['getnormalhealth','setnormalhealth','shellshock','stopshellshock'].index(r['method'])
    pre=kind==1 and val(r)<=0
    return (kind,int(r['client']),r['health'],r['maximum'],r['cw'],int(not r['errors']),int(pre),f(val(r)),r['returned'] or 0,r['after'][0],*r['after'][4:],len(r['reads']),r['ordinal'] or 0,int('warn' in r['calls']))
good=[];errors=[];excluded=[]
for i,row in enumerate(source):
    if row['method'] in ['shellshock','stopshellshock'] and row['argc']==1:excluded.append(i)
    elif row['errors']:errors.append(i)
    else:good.append(i)
assert len(excluded)==2
sets=[]
def add(name,ids,issue=0):
    player='p=getent("model","targetname");a=level.a;'
    rows=[source[i] for i in ids]
    reg=''
    if any(t['method']=='shellshock' for t in rows):
        size=max(t['ordinal'] or 0 for t in rows)
        assert not any(t['ordinal'] not in (size,None) for t in rows)
        names=['first']+[f'name{k}' for k in range(2,size)]+['Effect','EFFECT']
        reg=''.join('precacheShellshock('+json.dumps(t)+');' for t in names)
    if issue==11:reg=''
    script=player+reg+''.join(statement(t) for t in rows)
    assert len(script)<2700
    sets.append([name,script,ids,issue,int(not rows[-1]['errors'] and not issue)])
for i in range(0,len(good),28):
    batch=good[i:i+28]
    for ordinal in (2,15):
        group=[j for j in batch if (source[j]['ordinal'] or 2)==ordinal]
        if group:add(f'positive-{i}-{ordinal}',group)
for k in errors:add('error-'+str(k),[k])
for issue in range(1,12):
    client=issue not in (4,5)
    kind='shellshock' if issue in (6,7,8,10,11) else 'setnormalhealth'
    k=next(i for i in good if source[i]['method']==kind and source[i]['client']==client and source[i]['cw']==0x27f and val(source[i])==(.5 if kind=='setnormalhealth' else 3))
    add('fault-'+str(issue),[k],issue)
def emit(x):return '{'+','.join(str(v) for v in x)+'}'
def c(v):return json.dumps(v)
raw=[];records=[]
for name,body,ids,issue,success in sets:
    records.append(emit([c(name),c(body),len(raw),len(ids),issue,success]))
    raw.extend(ids)
content='''typedef struct {int kind,player,health,maximum,cw,ok,pre;uint32_t arg,result,after;int index,start,ms,reads,ordinal,warn;} Oracle;
typedef struct {const char*name,*script;int first,count,fault,ok;} Sample;
static const Oracle gold[]={
'''+',\n'.join(emit(decl(t)) for t in source)+'\n};\nstatic const int order[]='+emit(raw)+';\nstatic const Sample samples[]={\n'+',\n'.join(records)+'\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(*samples))\n'
target=w/'samples.inc'
if __name__=='verify':assert target.read_bytes()==content.encode()
else:target.write_bytes(content.encode())
print(len(sets),len(raw),len(good),len(errors),excluded)
