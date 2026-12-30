from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0646')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w.parent/'iteration-0624/rebuilt/obj/game'
skip={'g_trigger','g_cod1_gsc_test','g_spawn','gsc_fixture','gsc_session','g_cod1_entity_host'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==54
objs.append(w.parent/'iteration-0638/game-fields/obj/game/g_cod1_gsc_test.obj')
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"'+("../iteration-0624/rebuilt/obj/game/" if p.parent==obj else "../iteration-0638/game-fields/obj/game/")+p.name+'"' for p in objs)+'\n').encode())

d=Path("docs/optimization/native-game-runtime/evidence")
parent=d/'iteration-0512'
payload=(parent/'BUILD_INPUTS.json').read_bytes().replace(b'\r\n',b'\n')
assert pin(payload)==json.loads((parent/'MANIFEST.json').read_bytes())['files']['BUILD_INPUTS.json']
old=json.loads(payload)['generated']
def previous(k):
    body=(w.parent/'iteration-0512'/k).read_bytes()
    assert pin(body)==old[k],k
    return body
for k in ('admit.inc','support.inc','select.inc','filesystem.inc'):
    data=previous(k)
    if k=='admit.inc':
        key=b'(GscEntityFieldHost){NULL,ActorScriptClassify,ActorTrainingRead,ActorScriptFieldWrite}'
        assert data.count(key)==1
        data=data.replace(key,b'*G_Cod1ActorTrainingFieldHost()')
    if k=='select.inc':
        key=b'GscActorScriptedPrefixHost a={NULL,prefix};'
        assert data.count(key)==1
        data=data.replace(key,b'GscActorScriptedPrefixHost a=*G_Cod1ActorScriptedPrefixHost();')
        assert data.count(b't.user=a.user=b.user=s;')==1
        data=data.replace(b't.user=a.user=b.user=s;',b't.user=s;')
        data=data.replace(b'GscActorScriptedStartHost b={NULL,direct};',b'GscActorScriptedStartHost b=*G_Cod1ActorDirectStartHost();')
        data=data.replace(b'GscActorScriptStateHost st={NULL,script,track};',b'GscActorScriptStateHost st=*G_Cod1ActorScriptStateHost();')
        needle=b'CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));'
        assert data.count(needle)==1
        data=data.replace(needle,needle+b'\n CHECK(GscSelectThreadEntities(s,error,sizeof(error)));')
    if k=='filesystem.inc':
        key=b'!strncmp(path,"xanim/",6)'
        assert data.count(key)==1
        data=data.replace(key,b'(!strncmp(path,"xanim/",6)||!strncmp(path,"xmodel/",7)||!strncmp(path,"xmodelparts/",12))')
        key=b'remaining=0;readsDone++;'
        assert data.count(key)==1
        data=data.replace(key,key+b'if(cod1Sight)onSightRead();')
        key=b'    }else if(op!=G_PRINT)'
        assert data.count(key)==1
        data=b'extern int variant; static int cleanup; static void injectProfile(void);\n'+data.replace(key,b"""    }else if(op==G_COD1_DOBJ_FREE){
        const cod1DObjFree_t*q=va_arg(ap,const cod1DObjFree_t*);
        assert(variant==29&&!cleanup&&q&&q->version==COD1_DOBJ_VERSION&&q->bytes==sizeof(*q));
        assert(q->key.slot==144&&q->key.epoch==77&&q->key.lease==45&&q->key.generation==3);
        cleanup=1;result=COD1_DOBJ_OK;
    }else if(op==G_COD1_SPATIAL_ACTOR_UNLINK){
        const cod1SpatialActorUnlink_t*q=va_arg(ap,const cod1SpatialActorUnlink_t*);
        assert(variant==29&&cleanup==1&&q&&q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
        assert(q->key.slot==144&&q->key.epoch==77&&q->key.lease==45&&q->key.generation==3);
        g_entities[144].r.linked=qfalse;cleanup=2;result=COD1_SPATIAL_OK;
"""+key)
        data=data.replace(key,b"""    }else if(op==G_CVAR_VARIABLE_INTEGER_VALUE){
        const char*name=va_arg(ap,const char*);
        assert(name&&!strcmp(name,"g_cod1AnimProfile"));
        injectProfile();result=0;
"""+key)
        data=b'void WorldInstall(void*,int,int,const cod1SpatialActorLink_t*);\nint WorldMove(const cod1SpatialActorLink_t*);\nint WorldBox(const float*,const float*,int*,int);\nint WorldArea(const cod1SpatialAreaQuery_t*,int*,int,int*);\nvoid WorldStop(void);\nstatic int boxes,areas,checksumReads,linkCalls;static void box_test(int*,int*);static void area_test(int*,int*,int*);static void link_observe(int);\n'+data.replace(key,b"""    }else if(op==G_CVAR_VARIABLE_STRING_BUFFER){
        const char*key=va_arg(ap,const char*);
        char*dest=va_arg(ap,char*);
        int size=va_arg(ap,int);
        assert(key&&!strcmp(key,"sv_mapChecksum")&&dest&&size>=3);
        /* A controlled map cannot inherit the course's brush certificate. */
        ++checksumReads;memcpy(dest,"77",3);
    }else if(op==G_COD1_SPATIAL_ACTOR_LINK){
        const cod1SpatialActorLink_t*q=va_arg(ap,const cod1SpatialActorLink_t*);
        assert(q&&q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
        assert(q->key.slot==144&&q->key.epoch==77&&q->key.lease==45&&q->key.generation==3);
        assert(q->nativeContents==COD1_SPATIAL_ACTOR_CONTENTS&&q->hasDObj);
        ++linkCalls;result=WorldMove(q);link_observe(result);
    }else if(op==G_ENTITIES_IN_BOX){
        const float*low=va_arg(ap,const float*);
        const float*high=va_arg(ap,const float*);
        int*slots=va_arg(ap,int*);
        int cap=va_arg(ap,int);
        unsigned j;
        assert(low&&high&&slots&&cap==MAX_GENTITIES);
        for(j=0;j<3;j++){
            float extent=j==2?52.f:40.f,origin=g_entities[144].r.currentOrigin[j];
            assert(low[j]==origin-extent&&high[j]==origin+extent);
        }
        ++boxes;
        result=WorldBox(low,high,slots,cap);
        box_test(&result,slots);
    }else if(op==G_COD1_SPATIAL_AREA){
        const cod1SpatialAreaQuery_t*q=va_arg(ap,const cod1SpatialAreaQuery_t*);
        int*slots=va_arg(ap,int*);
        int cap=va_arg(ap,int);
        int*count=va_arg(ap,int*);
        assert(q&&q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&slots&&cap==MAX_GENTITIES&&count);
        assert(q->contentsMask&&((areas&1)?q->contentsMask==0x800000u:
            q->contentsMask==0x40000u||q->contentsMask==0x80000u||q->contentsMask==0x100000u));
        ++areas;result=WorldArea(q,slots,cap,count);area_test(&result,slots,count);"""+key)
        data=b"extern int touchTrial,touchFault,touchGap;\nstatic int triggerBinds,triggerLinks;\nextern void WorldBrush(int,int);\nstatic int contactCapsule(const float*,const float*,const gentity_t*);\n"+data.replace(key,b"    }else if(op==G_SET_BRUSH_MODEL){\n        gentity_t*t=va_arg(ap,gentity_t*);\n        const char*name=va_arg(ap,const char*);\n        assert(touchTrial&&t==g_entities+141&&level.spawning&&!strcmp(name,\"*17\")&&!t->r.linked);\n        t->r.bmodel=qtrue;t->s.modelindex=17;t->r.contents=-1;\n        VectorSet(t->r.mins,-512,touchTrial==2?touchGap:-512,-256);\n        VectorSet(t->r.maxs,512,touchTrial==2?touchGap+8:512,256);\n        ++triggerBinds;\n    }else if(op==G_LINKENTITY){\n        gentity_t*t=va_arg(ap,gentity_t*);\n        assert(touchTrial&&t==g_entities+141&&level.spawning&&triggerBinds==1&&!triggerLinks);\n        ++triggerLinks;\n        WorldBrush(141,1);\n    }else if(op==G_ENTITY_CONTACTCAPSULE){\n        const float*low=va_arg(ap,const float*);\n        const float*high=va_arg(ap,const float*);\n        const gentity_t*t=va_arg(ap,const gentity_t*);\n        result=contactCapsule(low,high,t);\n"+key)
    if k=='support.inc':
        needle=b' return r->epoch==77&&r->generation==3'
        assert data.count(needle)==1
        data=data.replace(needle,b' if(touchTrial&&r->slot==141){ extern int brushValid(const GscEntityRef*);return brushValid(r);}\n'+needle)
        key=b' *found=(!strcmp(n,"model")'
        assert data.count(key)==1
        data=data.replace(key,b" if(touchTrial&&!strcmp(k,\"targetname\")){\n    if(!strcmp(n,\"brush\")){*found=1;*r=(GscEntityRef){77,141,13};return 1;}\n    if(!strcmp(n,\"brush_ok\")||!strcmp(n,\"actor_ok\")||!strcmp(n,\"bad_touch\")){\n       extern void touch_observed(const char*);\n       touch_observed(n);*found=0;return 1;\n    }\n }\n"+b' extern void payload_observed(const char*,const char*);payload_observed(n,k);\n'+key)
    put(k,data)
assert all(pin((w.parent/'iteration-0418'/n).read_bytes())['bytes'] for n in ('human.atr','other.atr','scripted.txt'))
source=w/'candidate-src/src/game/gsc_host'
def text(n):return (source/n).read_text('utf-8-sig')
def section(s,start,end):
    left=s.index(start)
    right=s.index(end,left+len(start))
    return s[left:right].rstrip()+'\n'
def function(s,start):
    return section(s,start,'\n}')+'}\n'
host=text('g_cod1_gsc_test.c')
native=text('g_cod1_native_thread_frame.inc')
early=text('g_cod1_early_program_handoff.inc')
bridge=''.join(early.splitlines(True)[105:109])+'\n'
bridge+=section(host,'#include "g_cod1_map_clock.h"','static uint64_t GscActorMethodFrame')
for f in ['int G_Cod1GscPreparedBankLive(', 'int G_Cod1GscPreparedBankCurrent(', 'GscAnimationCatalogEntry*G_Cod1GscPreparedBankCopy(',
 'GscActorLeafSelection G_Cod1GscPreparedActorLeaves(', 'static int GscMapActorBankReport(']:
    bridge+=function(host,f)
bridge+=section(host,'#include "../cod1_gsc/animtime-profile.h"\nstatic int GscMapReceiverScope(', '\n}')+'}\n'
bridge+=section(host,'extern GscActorCatalogView MapSessionValidationView(', 'GscActorCatalogView G_Cod1MapReceiverView(')
bridge+=function(host,'GscActorCatalogView G_Cod1MapReceiverView(')
bridge+=section(host,'extern GscActorCatalogView MapSessionPrefixView(', 'GscActorCatalogView G_Cod1MapPrefixView(')
bridge+=function(host,'GscActorCatalogView G_Cod1MapPrefixView(')
bridge+='#include "g_cod1_map_controller_select.inc"\n'
assert bridge.splitlines()[-1] in host
put('bridge.inc',bridge.encode())
body=section(native,'typedef struct {GscSession*session;uint64_t id,epoch,generation;int now;} GscVehicleSessionFrame;',
            '#include "g_cod1_trigger_queue_host.inc"')
assert '#include "g_cod1_map_controller_frame.inc"' in host
body+='#include "g_cod1_map_controller_frame.inc"\n'
body+=function(host,'static int GscTestResumeFrame(')
put('driver.inc',body.encode())

server=w/'candidate-src/src/server'
world=(server/'sv_game.c').read_text('utf-8-sig')
mapping=''.join(function(world,name)for name in (
 'sharedEntity_t *SV_GentityNum( int num ) {','svEntity_t  *SV_SvEntityForGentity( sharedEntity_t *gEnt ) {',
 'sharedEntity_t *SV_GEntityForSvEntity( svEntity_t *svEnt ) {'))
put('world-map.inc',mapping.encode())

# Transfer complete definitions from production. Hash the whole source
# files and verify every transferred byte again in check.py.
world_sources={}
def excerpt(f,*ranges):
    b=(server/f).read_bytes()
    world_sources['src/server/'+f]=pin(b)
    rows=b.decode('utf-8-sig').splitlines()
    return ''.join('\n'.join(rows[a-1:b])+'\n' for a,b in ranges)
world_sources['src/server/sv_game.c']=pin((server/'sv_game.c').read_bytes())
world_body=excerpt('sv_world.c',(31,46),(87,98),(194,224),(233,406),(418,423),(432,473),(480,492))
world_body+=excerpt('sv_cod1_spatial.inc',(4,18),(21,72),(74,176),(180,191),(468,512))
world_body+=excerpt('sv_cod1_dobj.inc',(5,6),(9,17),(20,21),(23,58),(237,277),(348,348),(350,380))
world_body+=function((server/'sv_cod1_dobj_query.inc').read_text('utf-8-sig'),'static int CD_QueryResourcesValid(')
world_sources['src/server/sv_cod1_dobj_query.inc']=pin((server/'sv_cod1_dobj_query.inc').read_bytes())
world_body+=excerpt('sv_cod1_actor_model_apply.inc',(73,91))
model=excerpt('sv_cod1_precache.inc',(1,160))
model+='static void CDT_Set(unsigned slot,cdTree_t*owner,cod1DObjInstance_t*instance){abort();}\n'
model+=excerpt('sv_cod1_dobj.inc',(200,204))
model+='static int CD_ScriptEligible(const cod1ScriptModelRequest_t*q,sharedEntity_t**out){abort();}\n'
model+=excerpt('sv_cod1_dobj.inc',(382,389),(391,393))+'abort();}\n'
model+=excerpt('sv_cod1_actor_model_apply.inc',(1,72),(92,289))
put('world-method.inc',model.encode())
put('world-body.inc',world_body.encode())
vmFile=server.parent/'qcommon/vm.c'
world_sources['src/qcommon/vm.c']=pin(vmFile.read_bytes())
vm=vmFile.read_text('utf-8-sig')
case=section(world,'\tcase G_COD1_SPATIAL_POINT_SIGHT:','\n\tcase ')
dispatch=function(vm,'void *VM_ArgPtr(')
dispatch+='#define VMA(x) VM_ArgPtr(args[x])\n'
dispatch+='static int pairedDispatch(int *args){\n    switch(args[0]){\n'+case
dispatch+='    default: return COD1_SPATIAL_INVALID;\n    }\n}\n#undef VMA\n'
put('point-dispatch.inc',dispatch.encode())
# VM_DllSyscall passes the address of the first stack argument on x86.
# Keep that single function in its normal x86 TU in both configurations.
put('native.c',('#undef GAMEDLL\n#include "server.h"\n#include "vm_local.h"\n'+function(vm,'int QDECL VM_DllSyscall(')).encode())
put('world-sources.json',(json.dumps(world_sources,sort_keys=True,indent=2)+'\n').encode())

# Reuse only the eight units with identical production and stand inputs.
previous_build=d/'iteration-0628'
def proof(k):
    body=(previous_build/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(body)==json.loads((previous_build/'MANIFEST.json').read_bytes())['files'][k]
    return json.loads(body)
past=proof('BUILD_INPUTS.json')
prev=w.parent/'iteration-0628'
for fn in ['touch.inc','current.inc']:
    put(fn,(prev/fn).read_bytes())
for kind in ['plain','asan']:
    keep=past['components'][kind]['objects']
    old_dir=prev/kind
    checked={}
    inputs={}
    for p in (old_dir/'deps').glob('*.json'):
        result=json.loads(p.read_bytes())['Data']
        source=Path(result['Source']);obj=source.with_suffix('.obj').name
        if obj in ('probe.obj','map.obj','row.obj','gsc_fixture.obj','gsc_session.obj'):continue
        assert obj not in checked
        assert pin((old_dir/obj).read_bytes())==keep[obj]
        checked[obj]=keep[obj]
        for k in (result['Source'],*result['Includes']):
            path=Path(k).resolve()
            if path.is_relative_to(prev.resolve()):
                key=path.relative_to(prev.resolve()).as_posix()
                inputs['iteration-0628/'+key]=pin(path.read_bytes())
                if key.startswith('candidate-src/'):assert pin((w/key).read_bytes())==pin(path.read_bytes())
            elif path==Path('tools/tests/xanim_commands_test.c').resolve():
                inputs['tools/tests/xanim_commands_test.c']=pin(path.read_bytes())
            else:assert 'windows kits' in k.lower() or 'microsoft visual studio' in k.lower(),k
    assert len(checked)==8
    table=json.loads((prev/(kind+'-inputs.json')).read_bytes())
    def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
    assert aggregate(table)==past['components'][kind]['inputs']
    assert inputs.items()<=table.items()
    put(kind+'-prior.json',(json.dumps(dict(objects=checked,units=8,inputs=aggregate(inputs),files=len(inputs)),sort_keys=True,indent=2)+'\n').encode())
    put(kind+'-prior.rsp',('\n'.join('"../iteration-0628/'+kind+'/'+f+'"'for f in sorted(checked))+'\n').encode())
# VM peers are not part of this change. Check the original compiler
# input list on each mode against the current tree and its receipts.
prior=w.parent/'iteration-0634'
def prevdoc(n,f):
    p=d/f'iteration-{n:04d}'
    s=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(s)==json.loads((p/'MANIFEST.json').read_bytes())['files'][f]
    return json.loads(s)
old=prevdoc(634,'BUILD_INPUTS.json')
g=json.loads((w/'game-inputs.json').read_bytes())
game=json.loads((w/'GAME.json').read_bytes())
assert aggregate(g)==game['revision_aware_inputs']
peers=json.loads((w/'reused.json').read_bytes())
assert aggregate(peers)==game['reused']
assert json.loads((w/'objects.json').read_bytes()).items()<=peers.items()
for kind in ('plain','asan'):
    local={};frozen={}
    obj=old['components'][kind]
    base=json.loads((prior/(kind+'-inputs.json')).read_bytes())
    assert aggregate(base)==obj['inputs']
    for name in ('gsc_fixture','gsc_session'):
        dep=json.loads((prior/kind/'deps'/(name+'.c.json')).read_bytes())['Data']
        for k in [dep['Source']]+dep['Includes']:
            f=Path(k).resolve()
            if f.is_relative_to(prior.resolve()):
                key=f.relative_to(prior.resolve()).as_posix()
                assert key.startswith('candidate-src/')
                h=pin(f.read_bytes())
                assert h==base['iteration-0634/'+key]==g[key.split('/',1)[1]]==pin((w/key).read_bytes()),key
                local[key]=h
            else:assert 'windows kits' in k.lower() or 'microsoft visual studio' in k.lower(),k
        o=name+'.obj'
        frozen[o]=pin((prior/kind/o).read_bytes())
        assert frozen[o]==obj['objects'][o]
    put(kind+'-vm.json',(json.dumps(dict(objects=frozen,inputs=aggregate(local),files=len(local)),sort_keys=True,indent=2)+'\n').encode())
    print(kind,'verified peers',len(frozen),'inputs',len(local))
