from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0532')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session','g_cod1_entity_host','g_cod1_gsc_test'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==56
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
original=json.loads((w/'ORIGINAL.json').read_bytes())

wheels=original['wheels']
plan=[]
def make(i,a,fault=0,style=0):
    wheel=a['wheel'];method='getWheelSurface' if wheel else 'getSpeedMPH'
    if style==4:method=method.lower()
    if fault:success=int(fault in (22,23,24,28))
    else:success=int('result'in a)
    args=(['144' if a['kind']==5 else 'side'] if wheel and a['argc'] else [])
    args+=[str(x+1)for x in range(a['argc']-len(args))]
    if fault==29:args+=['1/0']
    src=('side='+json.dumps(wheel)+';' if wheel else '')
    action='v '+method+'('+','.join(args)+')'
    shape=1 if style==1 else 2 if style==2 else 3 if style==3 else 0
    sink=0
    if shape==1:src+=action+';'
    elif shape==2:src+='v setWaitSpeed('+action+');';sink=1
    else:
        src+='result='+action+';'
        if success:
            src+='if(!isdefined(result)){bad=1/0;}'
            if wheel:src+='if(result!='+json.dumps(a['result'])+'){bad=1/0;}'
            else:
                src+='v setWaitSpeed(result);';sink=1
            if shape==3:
                src+='if('+action+'<=8){bad=1/0;}';sink=1
    record=dict(id=i,target=145,cmd=src,kind=14 if wheel else 13,
        ok=success,fault=fault,style=shape,health=a['health'],type=a['type'],index=a['index'],raw=a['raw'],
        current=a.get('current',0),material=a.get('material',0),bits=0 if wheel else a.get('result',0),
        name=a.get('result','') if wheel else '',label=wheel if a['kind']==1 and a['argc'] else '',
        path=a.get('path',[]),after=a.get('modeout',0),contact=a.get('contact',[]),
        control={'class':1,'absent':2}.get(a['control'],0),sinks=sink,reads=0 if fault==29 else 2 if shape==3 else 1)
    plan.append(record)
for i,a in enumerate(original['rows']):
    if a['control']=='object':continue
    make(i,a)
matched=len(plan)
speed=next(a for a in original['rows']if not a['wheel']and a.get('current')==0x43300000 and a['type']==2)
tyre=next(a for a in original['rows']if a['wheel']=='front_left' and a['type']==1 and a.get('material')==6)
for fault in range(1,31):
    make(300+fault,tyre if fault in [4,8,12,16,20,23,25,30] else speed,fault)
for i,style in enumerate((1,2,3,4)):
    make(400+i,speed,0,style)
make(404,tyre,0,1)
make(405,tyre,0,4)
put('CASES.json',(json.dumps(dict(cases=len(plan),matched=matched,success=sum(p['ok']for p in plan),calls=sum(p['reads']for p in plan),
    control=sum(p['control']>0 for p in plan),sinks=sum(p['sinks']for p in plan),raw=pin((w/'ORIGINAL.json').read_bytes())),indent=2)+'\n').encode())
def c(a):
    rows=[str(a[k])for k in 'id target kind ok fault style health type index control sinks reads after'.split()]
    rows+=[hex(a[k])+'u'for k in 'raw current material bits'.split()]
    rows+=[json.dumps(a[k])for k in ('cmd','name','label')]
    rows+=[str(bool(a['path'])*1),str(bool(a['contact'])*1)]
    for key in ('path','contact'):rows+=['{'+','.join(hex(q&0xffffffff)+'u'for q in (a[key] or [0]))+'}']
    return '{'+','.join(rows)+'}'
table='''typedef struct {
 int id,target,kind,ok,fault,style,health,type,index,control,sinks,reads,after;
 unsigned raw,current,material,bits;
 const char*cmd,*name,*label;
 int path,contact;
 unsigned step[5],trace[3];
} Sample;
static const Sample samples[]={
'''+',\n'.join(c(a)for a in plan)+'\n};\nenum{SAMPLE_COUNT=sizeof(samples)/sizeof(samples[0])};\n'
table+='static const char*const expected_materials[]='+str(json.dumps(['default']+original['materials'][1:])).replace('[','{').replace(']','}')+';\n'
put('samples.inc',table.encode())
print(matched,len(plan),sum(x['ok']for x in plan),pin((w/'samples.inc').read_bytes()))
