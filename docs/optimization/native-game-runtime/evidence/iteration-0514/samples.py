from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0514')
orig=json.loads((w/'ORIGINAL.json').read_bytes())
types={'enter':1,'leave':2,'isin':3}
args={0:'undefined',1:'"bound"',2:'&"probe"',3:'(1.25,-2,3)',4:'1.25',5:'-32007'}
label={0:'',11:'old',17:'bound',18:'main'}
fn={'enter':'enterCriticalSection','leave':'leaveCriticalSection','isin':'isInCriticalSection'}
def c(s):return json.dumps(s)
def arr(vals):return '{'+','.join(str(v) for v in vals)+'}'
def entry(row):
    method=types[row['op']]
    ok=not row['refusal']
    value=row['result'] if method==3 and ok else 0
    before=row['before']
    after=row['after']
    if row['formatted']:label[19]=row['formatted'][0]
    text=label[after[34]]
    return '{'+','.join([str(method),str(int(ok)),str(value),arr(before[:34]),arr(after[:34]),c(text)])+'}'
cases=[]
expected=[]
for n,g in enumerate(orig['groups']):
    name=g['key'];steps=g['calls'];first=len(expected)
    statements=[]
    if name.startswith('invalid-'):statements.append('a=getent("actor","targetname");')
    else:statements.append('a=level.a;')
    for j,row in enumerate(steps):
        expected.append(entry(row))
        op=row['op']
        a=args[row['tag']] if row['argc'] else ''
        if row['argc']==2:a+=',undefined'
        q='a '+fn[op]+'('+a+')'
        if name=='ordered':
            if j==0:q='inCritSection=0;if(!('+q+')){'
            if j==1:q='a.criticalSectionDebugString="bou"+"nd";a enterCriticalSection(a.criticalSectionDebugString);inCritSection=1;}'
            if j==3:q='if(inCritSection){'+q+';}'
        if op=='isin' and not(name=='ordered' and j==0):q='value='+q
        statements.append(q+('' if q[-1] in '{}' else ';'))
    cases.append((name,''.join(statements),int(not steps[-1]['refusal']),first,len(steps),g['disabled'],0))
for i,k in enumerate(['host-before','host-in-label','plan-in-label','generation','script-absent','receiver-retired','wrong-epoch'],1):
    cases.append((k,'a=level.a;a enterCriticalSection('+('' if k=='script-absent' else '"bound"')+');',0,1,1,0,i))
table='''typedef struct {int kind,ok,value;uint32_t before[34],after[34];const char*label;} Expected;
typedef struct {const char*name,*script;int ok,first,count,disabled,fault;} CriticalCase;
static const Expected golden[]={
'''+',\n'.join(expected)+'\n};\nstatic const CriticalCase samples[]={\n'+',\n'.join('{'+','.join(map(c,r))+'}' for r in cases)+'\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(*samples))\n'
target=w/'samples.inc'
if __name__=='verify':assert target.read_bytes()==table.encode()
else:target.write_bytes(table.encode())
print(len(cases),len(expected))
