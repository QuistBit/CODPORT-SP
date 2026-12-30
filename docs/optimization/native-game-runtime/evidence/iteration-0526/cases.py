from pathlib import Path
import json,struct
w=Path('build/native-game-runtime/iteration-0526')
raw=json.loads((w/'ORIGINAL.json').read_bytes())
rows=raw['fields']['cases']
def put(n,data):
    if __name__=='verify':assert (w/n).read_bytes()==data
    else:(w/n).write_bytes(data)
tests=[];ops=[]
def dot(a,b,n):return a+'.'+('IgnoreMe' if n%2 else 'ignoreme')+b
def case(name,slot,count,fault=0,edit=''):
    q={144:'level.a',0:'getent("player","targetname")',145:'getent("object","targetname")',146:'getent("point","targetname")'}[slot]
    seq='o='+q+';';start=len(ops)
    if count:
        seq+='x=o.ignoreme;';ops.append((slot,-1,0,0,1))
        for j,r in [(i,z)for i,z in enumerate(rows)if z['slot']==slot and z['kind']]:
            if r['kind']==4:
                f=struct.unpack('<f',struct.pack('<I',r['value']))[0]
                value='0.999' if 0.998<f<1 else str(f)
                assert struct.pack('<f',float(value))==struct.pack('<f',f)
            else:
                value=str(r['result'])
                if value=='-2147483648':value='(-2147483647-1)'
                if value in ('0','1') and j%19<2:value=('false','true')[int(value)]
            seq+=dot('o','='+value+';',j)
            ops.append((slot,j,r['prior'],r['result'],1))
            seq+=dot('v=o',';',j+1)
            ops.append((slot,-1,r['result'],r['result'],1))
            seq+='if(v!='+('(-2147483647-1)' if r['result']==-2147483648 else str(r['result']))+'){bad=1/0;}'
    else:
        writing=edit!='read'
        seq+='o.ignoreme='+edit+';' if writing else 'x=o.ignoreme;'
        ops.append((slot,-2 if writing else -1,0,0,0))
    tests.append((name,seq,start,len(ops)-start,fault,1 if count else 0))
for slot in (144,0,145):
    case('word_'+str(slot),slot,1)
    case('undefined_'+str(slot),slot,0,0,'undefined')
    case('string_'+str(slot),slot,0,0,'"1"')
for s in ('read','1'):
    case('missing_'+s,146,0,0,s)
    for k in (1,2,3,4,5,6,7):
        case('invalid_%d_'%k+s,0 if k in (1,2,3)else 145,0,k,s)
def one(row):return '{'+','.join(map(json.dumps,row)).replace('-2147483648,','(-2147483647-1),')+'}'
s='static const unsigned int expectedBits[]={'+','.join(str(r['value'])+'u' for r in rows)+'};\n'
s+='typedef struct {int slot,index,before,after,ok;} Operation;\n'
s+='static const Operation series[]={\n'+',\n'.join(map(one,ops))+'};\n'
s+='typedef struct {const char*name,*script;int first,count,fault,ok;} Sample;\n'
s+='static const Sample samples[]={\n'+',\n'.join(map(one,tests))+'};\n'
s+='#define SAMPLE_COUNT (sizeof(samples)/sizeof(samples[0]))\n'
put('samples.inc',s.encode())
summary=dict(episodes=2*len(tests),ops=len(ops)*2,invalid=sum(not a[-1] for a in ops)*2,
    faults=2*sum(bool(a[4])for a in tests),changed=2*sum(a[2]!=a[3]for a in ops))
put('CASES.json',(json.dumps(dict(cases=tests,ops=ops,summary=summary),indent=2)+'\n').encode())
if __name__=='__main__':print(summary,max(len(t[1]) for t in tests))
