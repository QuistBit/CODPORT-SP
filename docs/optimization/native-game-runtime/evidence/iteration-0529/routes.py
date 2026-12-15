from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0529')
ev=Path('docs/optimization/native-game-runtime/evidence')
def prior(n,f):
    p=ev/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return raw.decode()
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
def put(name,t):
    b=t.encode()
    if __name__=='verify':assert (w/name).read_bytes()==b,name
    else:(w/name).write_bytes(b)
def read(k):return (w/k).read_text(encoding="utf-8-sig")
v=json.loads((w/'ORIGINAL.json').read_bytes())
rows=[]
def brace(x):
    if isinstance(x,(tuple,list)):return '{'+','.join(map(brace,x))+'}'
    if isinstance(x,int)and x>2147483647:return str(x)+'u'
    return json.dumps(x)
for t in v['motion']:
    rows.append([1550,t['count'],0,0,t['count'],0,0,0,[0],t['xy'],t['v'],t['yaw'],t['result'],t['args']])
for t in v['paths']:
    rows.append([1502,t['count'],t['lower'],t['upper'],t['full'],t['base'],t['remain'],t['tail'],t['edges']or[0],[0,0],[0,0,0],0,t['result'],t['args']])
assert len(rows)==484
def command(r):
    return 'v=a '+('getmotionangle' if r[0]==1550 else 'approxpathdist')+'('+('5' if r[-1]else '')+');'
def group(name,start,n,mutation):
    text='a=level.a;'+''.join(command(row)for row in rows[start:start+n])+'if(!isdefined(v)){bad=1/0;}'
    assert len(text)<2000
    return [name,text,start,n,mutation,int(not mutation),sum(row[1]>0 for row in rows[start:start+n]) if not mutation else int(mutation<=5 or mutation in (10,11,13))]
stance='v=a isstanceallowed("stand");v=a isstanceallowed("crouch");v=a isstanceallowed("prone");'
groups=[['stance'+str(j),'a=level.a;'+(stance*4 if not j else stance.split(';')[0]+';'),0,1 if j else 12,j,int(j==0),12 if j==0 else int(j<=5)] for j in range(9)]
for start in range(0,len(rows),44):
    groups.append(group('series'+str(start),start,min(44,len(rows)-start),0))
for m in (1550,1502):
    k=next(k for k,t in enumerate(rows)if t[0]==m and t[1]==(2 if m==1550 else 7))
    for mutation in range(1,14):
        if mutation==10 and m==1502:continue
        if mutation==13 and m==1550:continue
        groups.append(group(str(m)+'_hold'+str(mutation),k,1,mutation))
s='typedef struct {int method,count,low,high,total;uint32_t base,remain,tail,edges[32],aim[2],velocity[3],yaw,expect;int extra;} RouteRow;\n'
s+='static const RouteRow routes[]={\n'+',\n'.join(map(brace,rows))+'};\n'
s+='typedef struct {const char*name,*script;int start,calls,mutation,ok,resources;} Group;\n'
s+='static const Group groups[]={\n'+',\n'.join(map(brace,groups))+'};\n#define GROUPS (sizeof(groups)/sizeof(groups[0]))\n'
put('route_samples.inc',s)
info=dict(episodes=len(groups)*2,tests=[g[:1]+g[2:]for g in groups],angles=len(v['motion']),paths=len(v['paths']),matched=len(rows)*2,
          negative=2*sum(not g[5]for g in groups),resources=2*sum(g[6]for g in groups),attempts=2*sum(g[3]for g in groups[9:]))
put('GROUPS.json',json.dumps(info,indent=2)+'\n')
p=read('probe.c')
p=change(p,'#include "observer.inc"','#include "path.inc"')
p=change(p,';start_commands();',';start_path(session,id,v);')
p=change(p,'    begin_census();assert(G_Cod1ActorPlacedMapResourcesLoad(b));','    assert(G_Cod1ActorPlacedMapResourcesLoad(b));')
p=change(p,'    level.spawning=qfalse;', '    level.spawning=qfalse;G_Cod1EntityMapReady();assert(cod1EntityReady);')
put('route_actor.c',p)
a=prior(516,'path.inc')
a=change(a,'void map_observe(void){}','''static unsigned mapChecks;
void map_observe(void){if(window)++mapChecks;}''')
a=change(a,'    assert(r243StanceGameActive&&r243StanceGameActive->reading);','''    if(fault>=9){
        assert(r243ActorFloatGameActive&&window);
        if(groups[fault].mutation==11)++cod1EntityGeneration[144];
        else C1PFSetWord((unsigned char*)cod1Actors->defaults.pathWords,0x3ac,UINT32_C(0x42910000));
        injected=1;return;
    }
    assert(r243StanceGameActive&&r243StanceGameActive->reading);''')
r=read('reader.inc').strip()+'\n'
a=change(a,'static void start_path(',r+'static void start_path(')
a=change(a,'called=allocations=window=0;injected=0;', 'called=allocations=window=mapChecks=matches=refusals=span=compares=0;injected=0;')
a=change(a,'    assert(called==(fault?1:12)&&injected==(fault==4));',r'''    const Group*g=groups+fault;
    assert(called==g->calls&&injected==(g->mutation==4||g->mutation==11));
    assert(!r243ActorFloatGameActive&&!cod1ActorFloatRead.source&&!cod1ActorFloatRead.current&&!cod1ActorFloatRead.context);
    assert(fault<9||matches+refusals==called);
    assert(!allocations);
    printf("query matches=%u holds=%u map=%u span=%u compares=%u\n",matches,refusals,mapChecks,span,compares);''')
put('path.inc','#include "route_samples.inc"\n'+a)
s=read('map.c')
s=change(s,'#include "samples.inc"','#include "route_samples.inc"\nvoid nodes_retired(void);')
s=change(s,'samples[fault].fault==47?INT64_C(4294984346):17050','17050')
s=s.replace('samples[fault]','groups[fault]').replace('SAMPLE_COUNT','GROUPS')
s=change(s,'    finish();CHECK(gsc_session_destroy(s,NULL,0));','    finish();CHECK(gsc_session_destroy(s,NULL,0));nodes_retired();')
s=change(s,'    extern void matrix(void);matrix();','')
put('route_map.c',s)
stage=prior(506,'stage.c')
stage=stage[:stage.index('unsigned peek_chain')]+'''extern int fault;
void bind_owner(void);
void path_changed(void);
'''+stage[stage.index('static C1DPGraphCandidate*read_rows'):stage.index('void open_world')]+stage[stage.index('void bind_stage('):stage.index('    assert(peek_chain()')]
stage=change(stage,'    G_Cod1NodeRegistryClear();','    g_cod1MapEntities=qtrue;G_Cod1NodeRegistryClear();')
o=prior(506,'stage.c')
stage+='''    ++currents;
    if(fault==1)++cod1GraphTopologyRevision;
    if(fault==2)G_Cod1NodeGraphStageClear();
    if(fault==3)level.time+=50;
    if(fault==4)path_changed();
    if(fault==5)++out->incarnation;
    return 1;
}
uint64_t prepare_path'''+o[o.index('(GscSession*s',o.index('void prepared(')):o.index('    if(mode==4)')]+o[o.index('    stamp=++cod1GraphSerial;'):o.index('    currents=0;invalid_call();')]+r'''    currents=0;return stamp;
}
void nodes_retired(void){
    assert(!cod1GraphBusy&&!cod1NodeBusy&&!cod1GraphStaged&&!cod1GraphPrepared&&!cod1GraphPublished);
    printf("resources=%u retired=1\n",currents);
    assert(currents==(fault==0?12:fault>5?0:1));
}
'''

stage='#include <stdint.h>\n#include "route_samples.inc"\n'+stage
stage=change(stage,'    ++currents;','    ++currents;\n    int mutation=groups[fault].mutation;')
stage=stage.replace('if(fault==','if(mutation==').replace('if(mutation==4)','if(mutation==4||mutation==11)')
stage=change(stage,'currents==(fault==0?12:fault>5?0:1)','currents==groups[fault].resources')
put('route_stage.c',stage)
objs=read('objects.rsp').splitlines()
assert len(objs)==55 and not any(x.endswith('/g_spawn.obj"')for x in objs)
put('route.rsp','\n'.join(objs)+'\n')
v=change(read('vfs.py'),"Path(kind)/'test.exe'","Path(kind+'-path')/'test.exe'")
v=change(v,'len(runs)==98','len(runs)=='+str(2*len(groups)))
v=change(v,"kind+'-clips.json'","kind+'-path-clips.json'")
put('routes_vfs.py',v)
print('groups',len(groups),'sessions',info['episodes'],'resources',info['resources'])
model=json.loads(prior(504,'SORT.json'))['levels']['pathfinder']
sortedRows=(w.parent/'iteration-0504/pathfinder.sorted').read_bytes()
assert model['count']==1057
for raw,k in [(sortedRows[:116*1057],'sorted'),(sortedRows[116*1057:],'order')]:
    assert hashlib.sha256(raw).hexdigest()==model[k]['sha256']
for i,j,f in [(0,1007,0),(23,26,4),(178,4,24)]:
    assert int.from_bytes(sortedRows[116*i+40:116*i+42],'little')==j
    assert int.from_bytes(sortedRows[116*i+42:116*i+44],'little')==f
print('verified 1057',model['sorted']['sha256'])
