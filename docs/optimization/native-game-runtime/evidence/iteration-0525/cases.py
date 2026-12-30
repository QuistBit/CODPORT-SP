from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0525')
raw=json.loads((w/'ORIGINAL.json').read_bytes())
rows=raw['rows']
def put(n,data):
    if __name__=='verify':assert (w/n).read_bytes()==data
    else:(w/n).write_bytes(data)
start='a=getent("object","targetname");v=getent("point","targetname");b=spawnTurret("misc_turret",(0,0,0),"mg42_bipod_unmanned");'
# Partition observed rows by actual prior value. Neither record is overwritten
# by the probe. Traverse the same original command order on each owner.
chains=[[i]for i in range(80)if rows[i]['prior']==3]
todo=[i for i in range(80) if rows[i]['prior']!=3]
while todo:
    size=len(todo)
    for chain in chains:
        for i in sorted(todo,key=lambda j:rows[j]['prior']!=rows[j]['after']):
            if rows[i]['prior']==rows[chain[-1]]['after']:
                chain.append(i);todo.remove(i);break
    if len(todo)==size:
        needed=rows[todo[0]]['prior']
        chains.append([next(i for i in range(80) if rows[i]['prior']==3 and rows[i]['after']==needed)])
tests=[];ops=[]
def case(name,command,issue=0,direct=0):
    base=len(ops);s=start;state={145:3,147:3}
    for cmd in command:
        slot,text,key,code,old,new,valid=cmd
        assert state.get(slot,3)==old
        var={145:'a',147:'b',146:'v'}[slot]
        if text.startswith('@'):
            s+='label='+text[1:]+';';text='label'
        s+=var+' setTurretTeam('+text+');'
        if key>=0:
            ops.append([slot,key,code,old,new,valid])
        if valid and not issue:state[slot]=new
    tests.append((name,s,base,len(ops)-base,issue,direct,int(bool(valid and not issue)),state[145],state[147]))
def ref(i,slot):
    d=rows[i]
    param=json.dumps(d['text'])+(',777' if d['argc']>1 else '')
    v={'axis':1,'allies':2}.get(d['text'].lower(),0)
    return (slot,param,i,v,d['prior'],d['after'],int(not d['error']))
for n,ids in enumerate(chains):
    case('both_'+str(n),[ref(i,slot) for i in ids for slot in (145,147)])
for slot in (145,147):
    for i in range(80,90):case('label_%d_%d'%(slot,i),[ref(i,slot)])
    case('missing_'+str(slot),[(slot,'',-1,0,3,3,0)])
    case('undefined_'+str(slot),[(slot,'undefined',-1,0,3,3,0)])
    case('integer_'+str(slot),[(slot,'0',101,0,3,3,0)])
    case('float_'+str(slot),[(slot,'0.5',102,0,3,3,0)])
for i in (94,97):case('receiver_'+str(i),[ref(i,146)])
case('selected',[(145,'@"AXIS"',2,1,3,1,1),(147,'@"allies"',18,2,3,2,1)],direct=1)
for slot in (145,147):
    for code in (1,2,3,5,7,8,9,13,14,15,22)+((12,) if slot==145 else (16,17,18,19,20,21)):
        case('late_%d_%d'%(slot,code),[ref(2,slot)],issue=code)
def one(row):return '{'+','.join(map(json.dumps,row))+'}'
s='typedef struct {int slot,index,argument,before,after,ok;} Operation;\n'
s+='static const Operation series[]={\n'+',\n'.join(map(one,ops))+'};\n'
s+='typedef struct {const char*name,*script;int first,count,fault,direct,ok,placed,factory;} Sample;\n'
s+='static const Sample samples[]={\n'+',\n'.join(map(one,tests))+'};\n'
s+='#define SAMPLE_COUNT (sizeof(samples)/sizeof(samples[0]))\n'
put('samples.inc',s.encode())
summary=dict(episodes=2*len(tests),ops=len(ops)*2,invalid=sum(not a[-1] for a in ops)*2,
    faults=2*sum(bool(a[4])for a in tests),changed=2*(sum(a[3]!=a[4]for a in ops)-sum(bool(t[4])for t in tests)),chains=len(chains),priming=sum(map(len,chains))-80)
put('CASES.json',(json.dumps(dict(chains=chains,summary=summary),indent=2)+'\n').encode())
if __name__=='__main__':print(summary)
