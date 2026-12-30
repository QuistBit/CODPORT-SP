from pathlib import Path
import zipfile,sys,re,hashlib,json
w=Path('build/native-game-runtime/iteration-0531')

raw=(w.parent/'iteration-0418/human.atr').read_bytes()
lines=[l.strip() for l in re.sub(r"/\*.*?\*/","",raw.decode('latin1'),flags=re.S).splitlines()]
lines=[l.split('//')[0].strip() for l in lines if l.split('//')[0].strip()]
idx={};ls=[];parents=[0];groups=[]
for i,l in enumerate(lines):
    if l=='{':parents.append(len(ls));continue
    if l=='}':parents.pop();continue
    k=l.split()[0].lower()
    if ': complete' in l:groups.append(len(ls)+1)
    ls.append([len(ls)+1,k,i+1<len(lines) and lines[i+1]=='{',l[l.find(':')+1:].strip()if ':'in l else '',parents[-1]])

assert len(ls)==2077 and ls[148][1:] == ['walk_and_run_loops',True,'loopsync',75]
assert ls[141][3]=='nonloopsync' and ls[4][3]=='' and ls[149][4]==149 and ls[142][4]==142
assert hashlib.sha256(raw).hexdigest()=='9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'
o=json.loads((w/'ORIGINAL.json').read_bytes())
from collections import Counter
cases=[]
def token(n):return '%'+ls[n-1][1]
def script(n,producer,k,bits,fault,ok):
    args=token(n)+['',',5',',7,8'][k-1]
    if fault==18:args='17'
    if fault==19:args+=',1/0'
    if fault==20:args='x'
    call='level.a getAnimTime('+args+')'
    pre='x='+token(n)+';'
    if producer:pre+='level.a SetAnim('+token(producer)+',1,0.2,1);'
    if fault==21:pre+='wait 0.05;'
    if fault==22:return pre+call+';'
    if ok:
        result='v='+call+';if(!isdefined(v)){bad=1/0;}'
        if bits in (0,0x80000000,0x3f000000,0x3f800000,0x3e800000):
            result+='if(v!='+{0:'0',0x80000000:'0',0x3f000000:'0.5',0x3f800000:'1',0x3e800000:'0.25'}[bits]+'){bad=1/0;}'
        if fault==23:result+='if(('+call+'<0.5)!=1){bad=1/0;}'
        return pre+result
    return pre+'v='+call+';'
def add(tag,n,producer,k,bits,live,fault=0,ori=-1):
    ok=int(n!=5 and fault in (0,20,21,22,23,24,25,26))
    cases.append((tag,script(n,producer,k,bits,fault,ok),n,producer,k,bits,int(live),fault,ori,ok))
excluded=Counter()
for i,r in enumerate(o['rows']):
    if r['type']!=11:excluded['different entity']+=1;continue
    if not r['bank']:excluded['client context']+=1;continue
    group=r['children']!=0
    mode=r['flags']&3
    if group and mode==3:excluded['both sync flags']+=1;continue
    n={0:5,1:149,2:142}[mode]if group else 273
    active=r['live']!=0
    producer={5:273,149:150,142:143,273:273}[n] if active else 0
    add('original-'+str(i),n,producer,r['args'],r.get('value',0),active,0,i)
matched=len(cases)
for n in [149,142,273,282,284]:
    producer={149:150,142:143}.get(n,n)
    for k in (0,1):add(f'producer-{n}-{k}',n,producer,1,0,1,20+k)
add('sibling',282,273,1,0,0,20)
add('statement',149,150,3,0x3e800000,1,22)
add('threshold',149,150,1,0x3effffff,1,23)
for i in list(range(1,20))+[24,25,26,27,28,29,30]:
    n=149 if i in (4,8,12,16,24,25)else 273
    add(f'control-{i}',n,150 if n==149 else n,1,0x3e800000,1,i)
def emit(t):return '{'+','.join(str(v)for v in t)+'}'
rows=[emit([json.dumps(t[0]),json.dumps(t[1]),*t[2:5],str(t[5])+'u',*t[6:]])for t in cases]
text='''typedef struct {const char*tag,*script;int n,producer,args;unsigned bits;int live,issue,original,ok;} Sample;
static const Sample samples[]={
'''+',\n'.join(rows)+'\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(*samples))\n'
info=dict(sessions=len(rows),original=matched,omitted=excluded,accepted=sum(r[-1]for r in cases),
          matched_values=sum(r[-1]for r in cases[:matched]),producers=sum(bool(r[3])for r in cases),
          asset=hashlib.sha256(raw).hexdigest(),plan=hashlib.sha256(text.encode()).hexdigest())
print(info)
for name,data in [('samples.inc',text),('CASES.json',json.dumps(info,indent=2)+'\n')]:
    if __name__=='verify':assert (w/name).read_bytes()==data.encode()
    else:(w/name).write_bytes(data.encode())
