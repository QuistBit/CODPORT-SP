from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0612')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w.parent/'iteration-0605/rebuilt/obj/game'
skip={'g_spawn','gsc_fixture','gsc_session','g_cod1_entity_host'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==56
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"../iteration-0605/rebuilt/obj/game/'+p.name+'"' for p in objs)+'\n').encode())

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
        data=b'static int boxes,areas,checksumReads;\n'+data.replace(key,b"""    }else if(op==G_CVAR_VARIABLE_STRING_BUFFER){
        const char*key=va_arg(ap,const char*);
        char*dest=va_arg(ap,char*);
        int size=va_arg(ap,int);
        assert(key&&!strcmp(key,"sv_mapChecksum")&&dest&&size>=3);
        /* A controlled map cannot inherit the course's brush certificate. */
        ++checksumReads;memcpy(dest,"77",3);
    }else if(op==G_ENTITIES_IN_BOX){
        const float*low=va_arg(ap,const float*);
        const float*high=va_arg(ap,const float*);
        int*slots=va_arg(ap,int*);
        int cap=va_arg(ap,int);
        unsigned i,j;
        assert(low&&high&&slots&&cap==MAX_GENTITIES);
        for(j=0;j<3;j++){
            float extent=j==2?52.f:40.f,origin=g_entities[144].r.currentOrigin[j];
            assert(low[j]==origin-extent&&high[j]==origin+extent);
        }
        ++boxes;
        for(i=0;i<level.num_entities;i++){
            const gentity_t*e=g_entities+i;
            if(!e->r.linked||!e->inuse)continue;
            for(j=0;j<3;j++)if(e->r.currentOrigin[j]+e->r.maxs[j]<low[j]||
                                e->r.currentOrigin[j]+e->r.mins[j]>high[j])break;
            if(j==3)slots[result++]=(int)i;
        }
        assert(result==1&&slots[0]==144);
    }else if(op==G_COD1_SPATIAL_AREA){
        const cod1SpatialAreaQuery_t*q=va_arg(ap,const cod1SpatialAreaQuery_t*);
        int*slots=va_arg(ap,int*);
        int cap=va_arg(ap,int);
        int*count=va_arg(ap,int*);
        unsigned i,j;
        assert(q&&q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&slots&&cap==MAX_GENTITIES&&count);
        assert(q->contentsMask&&((areas&1)?q->contentsMask==0x800000u:
            q->contentsMask==0x40000u||q->contentsMask==0x80000u||q->contentsMask==0x100000u));
        *count=0;++areas;
        for(i=0;i<level.num_entities;i++){
            const gentity_t*e=g_entities+i;
            if(!e->r.linked||!e->inuse||!(e->r.contents&q->contentsMask))continue;
            for(j=0;j<3;j++)if(e->r.currentOrigin[j]+e->r.maxs[j]<q->mins[j]||
                                e->r.currentOrigin[j]+e->r.mins[j]>q->maxs[j])break;
            if(j==3)slots[(*count)++]=(int)i;
        }
        result=COD1_SPATIAL_OK;
"""+key)
    if k=='support.inc':
        key=b' *found=(!strcmp(n,"model")'
        assert data.count(key)==1
        data=data.replace(key,b' extern void payload_observed(const char*,const char*);payload_observed(n,k);\n'+key)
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
