"""Differential /O2 test for the optional native Actor field directory.

Reuse the ordinary VM -> Session -> GAME fixture, including all of its
revocations. Only the unrelated value providers and map owner are fixtures.
No result, callback trace or logical lifetime is allowed to change.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_actor_classification_test as actor
from run_actor_eye_query_test import function
from run_campaign_vehicle_event_test import CAMPAIGN, ROOT, stage


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"field test anchor not unique: {old}")
    return text.replace(old, new)


DECL = r"""
#include "gsc_actor_field_index.h"
#include <stdarg.h>
enum {V_NUMBER=1,V_ENTITY=13,V_VEHICLE_NODE=20,ENTITY_PROPERTY_ORIGIN=77};
typedef struct {
    GscEntityRef entity;int kind,payload;float vector[3];
    int integer,integer_exact;int32_t integer_value;float number;
} Value;
static unsigned selectedFields,indexCalls,originalCalls,validations,legacyNames,cmp,expireAt;
static unsigned long long probes,comparisons;
static char diagnostic[512];
static volatile int wrongEffect;
static int counted_compare(const char *a,const char *b){++cmp;return Q_stricmp(a,b);}
#define Q_stricmp counted_compare
"""

BINDINGS = r"""
/* Distinct observable effects keep even identically folded /O2 test builds
 * from equating a foreign binding with the selected getter or setter. */
#define RF(fn,n) static int fn(void*u,const GscEntityRef*e,const char*name,GscStringCastValue*v,char*msg,size_t cap){wrongEffect+=n;return 0;}
#define WF(fn,n) static int fn(void*u,const GscEntityRef*e,const char*name,const GscStringCastValue*v,char*msg,size_t cap){wrongEffect+=n;return 0;}
#define RR(fn,n) static int fn(void*u,const GscEntityRef*e,const char*name,GscEntityRef*v,char*msg,size_t cap){wrongEffect+=n;return 0;}
#define WR(fn,n) static int fn(void*u,const GscEntityRef*e,const char*name,const GscEntityRef*v,char*msg,size_t cap){wrongEffect+=n;return 0;}
RF(EntityRuntimeFieldRead,1)
WF(EntityRuntimeFieldWrite,2)
RR(ActorRuntimeReadReference,3)
WR(ActorRuntimeWriteReference,4)
RF(Cod1CampaignFieldRead,5)
WF(Cod1CampaignFieldWrite,6)
RF(session_actor_read,7)
WF(session_actor_write,8)
RR(session_actor_read_reference,9)
WR(session_actor_write_reference,10)
RF(session_map_item_actor_read,11)
WF(session_map_item_actor_write,12)
RR(session_map_item_actor_read_reference,13)
WR(session_map_item_actor_write_reference,14)
"""

BIND = r"""
    s.actor_bootstrap.fields=Cod1CampaignFields();
    r.entity_fields.read=composed?session_map_item_actor_read:session_actor_read;
    r.entity_fields.write=composed?session_map_item_actor_write:session_actor_write;
    r.entity_fields.read_reference=composed?session_map_item_actor_read_reference:session_actor_read_reference;
    r.entity_fields.write_reference=composed?session_map_item_actor_write_reference:session_actor_write_reference;
    selectedFields=indexCalls=originalCalls=validations=legacyNames=expireAt=0;
    diagnostic[0]=0;
#if C1_ACTOR_FIELDS
    G_Cod1BuildActorFieldIndex(&s.actor_field_index);
    assert(s.actor_field_index.ready);
#endif
"""

STATE = r"""
static int dynamicLookups,nativeReads,referenceReads,properties,allowRead,missing;
static int state_field_index(GscRuntime *rt,const Value *owner,const char *field){
    ++dynamicLookups;return missing?-1:0;
}
static int entity_field_read(GscRuntime *rt,const GscEntityRef *q,const char *field,int line,Value *v,int *checked){
    assert(!rt->entity_field_busy&&*checked==0);++nativeReads;return allowRead;
}
static int entity_field_read_reference(GscRuntime *rt,const GscEntityRef *q,const char *field,int line,Value *v,int *checked){
    assert(!rt->entity_field_busy&&*checked==0);++referenceReads;return allowRead;
}
#define control_metadata_name(name) (!Q_stricmp(name,"target")||!Q_stricmp(name,"targetname"))
#define bridge_control_string(r,v,n,l,o) (wrongEffect+=15,0)
#define bridge_property_read(r,v,p,l,o) (++properties,1)
#define damage_origin_capture(r,q,v) ((void)0)
#define vehicle_node_field_read(r,v,n,l,o) (wrongEffect+=16,0)
"""

ADDED = r"""
static const char *const canonical[]={
    "enemy","grenade","target","targetname",
#include "gsc_entity_native_fields.inc"
};
static void probe(int composed,const char *name,int writing){
    int checked=0,result,count=session_map_item_count(name);
    GscEntityRef input={7,3,8};
    int expected=EntityRuntimeFieldClassify(NULL,&input,name,NULL,0);
    selectedFields=indexCalls=originalCalls=validations=legacyNames=cmp=0;
    scans=maps=checks=items=0;
    result=entity_field_classify_read(&r,&input,name,21,writing?NULL:&checked,EVAL_RUN);
    assert(result==expected&&!r.entity_field_busy&&!r.error[0]);
    assert(scans==1&&checks==count&&items==(composed&&count));
    assert(maps==(composed&&count?0:2)&&validations==(composed&&count?0:1));
    if(!writing)assert(checked==(expected==GSC_ENTITY_FIELD_DYNAMIC?EVAL_RUN:1));
    assert(selectedFields==(C1_ACTOR_FIELDS&&!count));
    assert(indexCalls==selectedFields&&originalCalls+indexCalls==validations);
    if(selectedFields)assert(cmp<=1&&!legacyNames);
    ++probes;comparisons+=cmp;
}
static void corpus(int c){
    unsigned i,n,b,d;
    char field[128];
    reset(c);
    for(i=0;i<sizeof(canonical)/sizeof(*canonical);++i){
        const char *s=canonical[i];
        probe(c,s,0);probe(c,s,1);
        for(n=0;s[n];++n){
            strcpy(field,s);
            field[n]^=32;probe(c,field,0);
            if(n){field[n]=0;probe(c,field,0);}
        }
        strcpy(field,s);strcat(field,"x");probe(c,field,1);
    }
    probe(c,"origin",0);probe(c,"ANGLES",0);probe(c,"custom_name",0);
    for(b=1;b<=255;++b){
        char t[2]={(char)b,0};probe(c,t,0);
        for(d=1;d<=255;++d){
            char pair[6]={(char)b,(char)d,'a','l','e',0};
            probe(c,pair,d&1);
        }
    }
    memset(field,'X',sizeof(field));field[127]=0;probe(c,field,1);
}
static int change_name(void *u,const GscEntityRef *ref,const char *name,char *error,size_t n){
    assert(r.entity_field_busy&&n==256);
    for(unsigned i=0;i<n;++i)assert(error[i]==0);
    ((char *)name)[126]=9;++foreign;return GSC_ENTITY_FIELD_DYNAMIC;
}
static int nested(void *u,const GscEntityRef *ref,const char *name,char *error,size_t n){
    assert(r.entity_field_busy);++foreign;
    assert(entity_field_classify_read(&r,ref,name,42,NULL,1)==-1&&r.entity_field_busy);
    return GSC_ENTITY_FIELD_DYNAMIC;
}
static void faults(int c){
    char mutableName[128]="custom";
    char over[129];
    memset(over,'x',sizeof(over));over[128]=0;
    for(int i=0;i<8;i++){
        reset(c);
        switch(i){
            case 0:r.entity_fields.read=EntityRuntimeFieldRead;break;
            case 1:r.entity_fields.write=EntityRuntimeFieldWrite;break;
            case 2:r.entity_fields.read_reference=read_ref;break;
            case 3:r.entity_fields.write_reference=ActorRuntimeWriteReference;break;
            case 4:s.actor_bootstrap.fields.read=EntityRuntimeFieldRead;break;
            case 5:s.actor_bootstrap.fields.write=EntityRuntimeFieldWrite;break;
            case 6:s.actor_bootstrap.fields.read_reference=read_ref;break;
            case 7:s.actor_bootstrap.fields.write_reference=session_actor_write_reference;break;
        }
        run("anim_pose",1,1,0,1);
        assert(!selectedFields&&!indexCalls&&originalCalls==1&&validations==1&&maps==2);
    }
    reset(c);expireAt=1;run("test",1,-1,1,0);
    assert(maps==1&&validations==0&&!indexCalls&&!originalCalls);
    reset(c);expireAt=2;run("test",1,-1,1,0);
    assert(maps==2&&validations==1&&(indexCalls+originalCalls)==1);
    reset(c);s.actor_bootstrap.fields.classify=change_name;
    run(mutableName,1,-1,1,0);
    assert(foreign==1&&!selectedFields&&mutableName[126]==0&&!strcmp(mutableName,"custom"));
    reset(c);s.actor_bootstrap.fields.classify=nested;
    run("custom",1,-1,0,0);assert(r.error[0]&&foreign==1&&!selectedFields);
    reset(c);run("",1,-1,0,0);
    reset(c);run(over,1,-1,0,0);assert(!selectedFields&&!validations&&!maps);
    reset(c);run(NULL,1,-1,0,0);
    reset(c);run("target",1,1,0,1);
    ++cod1EntityGeneration[3];checks=scans=maps=0;
    run("target",1,-1,1,0);
    assert(maps==2&&validations==2&&strstr(diagnostic,"target field requires a live entity"));
    reset(c);++cod1EntityGeneration[3];run("unknown",1,-1,1,0);
    assert(strstr(diagnostic,"native field namespace requires current ready-map identity"));
    reset(c);r.entity_certificate_busy=1;run("enemy",1,-1,0,0);
    assert(!selectedFields&&!maps);
    reset(c);cod1ScriptReservation[3]=8;run("enemy",1,2,1,1);
    assert(reserved==1&&!selectedFields);
    reset(c);run("cOuNt",1,1,1,1);assert(!selectedFields&&items==c);
    if(c){
        reset(1);s.grenade_items_enabled=0;run("anim_pose",1,-1,1,0);
        assert(!validations&&!maps&&!items);
    }
    /* Repeat the same access in both builds. A disabled directory
     * must exercise the same fallback as a build without an index. */
    reset(c);
#if C1_ACTOR_FIELDS
    s.actor_field_index.ready=0;
#endif
    run("anim_pose",1,1,0,1);
    assert(!selectedFields&&originalCalls==1&&validations==1);
}
static void shadow(int c){
    const char *names[]={"anim_pose","targetname","enemy","favoriteenemy","count","custom","origin"};
    int expected[]={1,1,2,3,1,0,0};
    for(int i=0;i<7;i++)for(allowRead=0;allowRead<=1;allowRead++){
        Value owner={0},out={0};int checked=0;
        reset(c);owner.kind=V_ENTITY;owner.entity=task.certificate.owner;
        r.controls_enabled=1;r.state_fields[0].value.payload=111;
        dynamicLookups=nativeReads=referenceReads=properties=0;
        int ok=state_field_value_read(&r,&owner,names[i],25,&out,
            i==6?ENTITY_PROPERTY_ORIGIN:-1,&checked,EVAL_RUN);
        assert(ok==(expected[i]?allowRead:1));
        assert(nativeReads==(expected[i]==1)&&referenceReads==(expected[i]>=2));
        assert(properties==(i==6)&&dynamicLookups==(i==5));
        assert((out.payload==111)==(i==5)&&checked==(i==5?EVAL_RUN:0));
        assert(!r.entity_field_busy&&!wrongEffect);
    }
    /* A single result has implicit size one only after the native and
     * script tables have both declined the name. */
    for(int enabled=0;enabled<=1;enabled++)for(int absent=0;absent<=1;absent++){
        Value owner={0},out={0};int checked=0;
        reset(c);owner.kind=V_ENTITY;owner.entity=task.certificate.owner;
        r.controls_enabled=1;r.arrays_enabled=enabled;r.state_fields[0].value.payload=111;
        missing=absent;dynamicLookups=nativeReads=referenceReads=properties=0;
        assert(state_field_value_read(&r,&owner,"SiZe",25,&out,-1,&checked,EVAL_RUN));
        assert(dynamicLookups==1&&!nativeReads&&!referenceReads&&!properties&&checked==EVAL_RUN);
        if(!absent)assert(out.payload==111&&!out.integer_exact);
        else if(enabled)assert(out.kind==V_NUMBER&&out.integer_exact&&out.integer_value==1);
        else assert(!out.kind&&!out.payload);
        assert(!r.entity_field_busy&&!wrongEffect);
    }
    missing=0;
}
int main(void){
    if(inherited())return 1;
    for(int c=0;c<=1;++c){corpus(c);faults(c);shadow(c);}
    printf("cases=%u probes=%llu comparisons=%llu\n",cases,probes,comparisons);
    return 0;
}
"""


def body(game):
    cod=game/"cod1_gsc"
    host=CAMPAIGN/"src/game/gsc_host"
    native=(host/"g_cod1_entity_host.c").read_text(encoding="utf-8")
    binding=(host/"g_cod1_actor_bootstrap_host.inc").read_text(encoding="utf-8")
    session=(cod/"gsc_session.c").read_text(encoding="utf-8")
    state=(cod/"gsc_vm_state.inc").read_text(encoding="utf-8")
    q=(ROOT/"src/game/q_shared.c").read_text(encoding="utf-8")
    strings="\n".join(function(q,s) for s in ("int Q_islower(", "int Q_stricmpn(", "int Q_stricmp("))
    code=actor.body(game)
    code=once(code,"#define Q_stricmp _stricmp",strings+DECL)
    code=once(code,"struct GscRuntime {","""struct GscRuntime {
    int controls_enabled,arrays_enabled;
    struct {Value value;} state_fields[1];
    struct {int invoke;} damage;""")
    code=once(code,"struct GscSession {","""struct GscSession {
#if C1_ACTOR_FIELDS
    GscActorFieldIndex actor_field_index;
#endif""")
    code=once(code,"(void)line;(void)msg;rt->error[0]=1;return 0;",
              """va_list args;(void)line;va_start(args,msg);
    vsnprintf(diagnostic,sizeof(diagnostic),msg,args);va_end(args);
    rt->error[0]=1;return 0;""")
    code=once(code,"++maps;return receipt==12&&!expired;",
              "++maps;return receipt==12&&!expired&&maps!=expireAt;")
    code=once(code,"    GscEntityRef allocation;","    ++validations;\n    GscEntityRef allocation;")
    code=once(code,"    if (!EntityTargetName(name)) return ActorScriptClassify(",
              "    ++originalCalls;\n    if (!EntityTargetName(name)) return ActorScriptClassify(")
    code=once(code,"    size_t n;if(!source)return 0;memset(out,0,128);",
              "    ++legacyNames;\n    size_t n;if(!source)return 0;memset(out,0,128);")
    module=native[native.index('#include "../cod1_gsc/gsc_actor_field_index.h"'):
                  native.index("/* ActorInheritedCertificate calls EntityValidate directly.")]
    module=module.replace("../cod1_gsc/","")
    module=once(module,"    unsigned id;","    ++indexCalls;\n    unsigned id;")
    fragments=[module,BINDINGS,
               function(native,"const GscEntityFieldHost *G_Cod1ActorTrainingFieldHost("),
               function(binding,"static GscEntityFieldHost Cod1CampaignFields("),
               "#if C1_ACTOR_FIELDS",
               function(binding,"int G_Cod1CampaignFieldBindings("),
               function(session,"int gsc_session_actor_classify_checked("),
               "#endif"]
    op=once("\n".join(fragments),"    *out=-1;","    ++selectedFields;\n    *out=-1;")
    code=once(code,"static int entity_field_begin(",op+"\nstatic int entity_field_begin(")
    code=once(code,"    task.status=TASK_READY;task.certificate.owner=owner;",
              BIND+"    task.status=TASK_READY;task.certificate.owner=owner;")
    code=once(code,"int main(void){","static int inherited(void){")
    scalar=(cod/"gsc_vm_scalar.inc").read_text(encoding="utf-8")
    fixture=(cod/"gsc_fixture.c").read_text(encoding="utf-8")
    return "\n".join((code,STATE,function(fixture,"static int control_field_equal("),
                      function(scalar,"static void scalar_integer("),
                      function(state,"static int state_field_value_read("),ADDED))


def run(candidate,asan):
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)
        stage(path)
        (path/"field_index.c").write_text(body(path/"src/game"),encoding="utf-8")
        flags=["/Od","/Zi","/fsanitize=address"] if asan else ["/O2"]
        subprocess.run(["cl","/nologo","/W3","/MT","/std:c11",*flags,
                        "/D_CRT_SECURE_NO_WARNINGS","/DCOD1_GSC_TEST_WIP=1","/DCOD1_GSC_EVAL_SCOPE=1",
                        f"/DCOD1_GSC_ACTOR_FIELDS={candidate}","/Isrc/game","/Isrc/game/cod1_gsc",
                        "field_index.c","/link","/incremental:no","/stack:8388608"],cwd=path,check=True)
        return subprocess.check_output([path/"field_index.exe"],cwd=path,text=True).strip()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    args=parser.parse_args()
    control=run(0,args.asan)
    candidate=run(1,args.asan)
    old,a=control.rsplit(" comparisons=",1)
    new,b=candidate.rsplit(" comparisons=",1)
    if old!=new or int(b)>=int(a):
        raise AssertionError((control,candidate))
    print(new,f"legacy comparisons={a} indexed comparisons={b}")


if __name__=="__main__":
    main()
