"""E0402 frame prefix with new query consumers, including a reused target."""
from pathlib import Path
import hashlib
w=Path('build/native-game-runtime/iteration-0401')
def read(name,sha):
    data=(w.parent/'iteration-0400'/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==sha
    return data
f=read('frame_probe.c','45655378f92c6c3522a9ed45d33162f523c9f6db84c8b64f3177d1696d200042').decode()
s=read('session_probe.c','118facb7e56926e4bbdbb31024851defb3a4bdce7e02412b66815bea0c7cdd96').decode()
clip=read('input.local','19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704')
s=s.replace('char code[1200]', 'char code[2400]').replace('    strcpy(code,','    snprintf(code,sizeof(code),')
s=s.replace('t setorigin((5,0,0)); t EndPrediction();"',r'''t setorigin((5,0,0));"
        "if(t getGroundEntType() == \"none\") t setorigin((10,0,0));"
        "if(t getGroundEntType() == \"world\") t setorigin((11,0,0));"
        "if(t getGroundEntType() == \"obstacle\") t setorigin((12,0,0));"
        "hit=t getHitEntType();"
        "if(hit == \"none\") t setorigin((13,0,0));"
        "if(hit == \"world\") t setorigin((14,0,0));"
        "if(hit == \"obstacle\") t setorigin((15,0,0));"
        "if(hit != \"none\") { a=t getHitYaw(); t setorigin((a,0,0)); }"
        "if(t isDeflected() == 0) t setorigin((16,0,0)); %s t EndPrediction();"
        "if(t getGroundEntType() == \"none\") t setorigin((17,0,0));"
        "if(t getHitEntType() == \"none\") t setorigin((18,0,0));"
        "if(t isDeflected() == 213) t setorigin((19,0,0));"''')
s=s.replace('t setorigin((z,0,0)); }");','t setorigin((z,0,0)); }",mode==6?"a=t getHitYaw();":"");')
f=f.replace('static int starts,ends,failed,steps,wake;', 'static int starts,ends,failed,steps,wake,reads,marks;')
f=f.replace('    if(ok) {\n        CHECK(out->kind', '''    if(request->method>=GSC_ACTOR_GET_GROUND_TYPE){
        ++reads;return ok;
    }
    if(ok) {
        CHECK(out->kind''')
f=f.replace('    if(copy.method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES)', '    if(copy.method>=GSC_ACTOR_GET_GROUND_TYPE)return;\n    if(copy.method==GSC_ACTOR_PREDICT_ORIGIN_ANGLES)')
f=f.replace('    if(fault==8)G_Cod1NodeGraphStageClear();','')
f=f.replace('    if(!fault){\n        t->fraction', '''    if(fault!=1 && fault!=8){
        if(traced==1 && fault!=0 && fault!=6){
            t->fraction=.5f;t->entityNum=fault==10?ENTITYNUM_WORLD:145;
            memcpy(t->endpos,q->start,12);t->endpos[2]-=.25f;
            t->plane.normal[1]=1;t->contents=1;
            return COD1_SPATIAL_OK;
        }
        t->fraction''').replace('qtrue;t->entityNum=ENTITYNUM_WORLD;', 'qtrue;t->entityNum=fault==8?145:ENTITYNUM_WORLD;')
f=f.replace('    memcpy(p+0x4c,box,24);', '''    p[0x105]=213;
    reads=marks=0;
    memset(cod1PathEntities+145,0,sizeof(cod1PathEntities[145]));
    g_entities[145].s.number=145;g_entities[145].inuse=qtrue;
    cod1EntityGeneration[145]=9;
    cod1ActorByEntity[145]=cod1SentientByEntity[145]=2;
    cod1Actors[1].owner=cod1Sentients[1].owner=(GscEntityRef){77,145,9};
    cod1Actors[1].serial=cod1Sentients[1].serial=21;
    cod1Actors[1].sentientIndex=cod1Sentients[1].actorIndex=1;
    cod1Sentients[1].kind=COD1_ACTOR_LEASE_ACTOR;
    cod1Actors[1].nativeDataInitialized=1;
    cod1Actors[1].nativeData.entity.nativeEntityFlags=fault==3?0x2b000:0x2f000;
    cod1Actors[1].nativeData.entity.nativeContents=0x4000;
    g_entities[145].flags=fault==3?0x4000:0;
    memcpy(p+0x4c,box,24);''')
f=f[:f.index('static void ObserveMovement(void){')]+'''static void ObserveMovement(void){
    if(cod1Actors->defaults.allocation.cell025c==4)++callback;
}
static void CheckPublished(void){
    uint32_t flags;
    CHECK(!observed && !live && !ends && steps==2 && !groundWake);
    CHECK(nodes[273].oldPhase==nodes[273].phase && nodes[273].currentWeight==.75f);
    CHECK(G_Cod1PathEntityRead(&cod1Actors[1].owner,&flags) && flags==0x3000);
    CHECK(fwrite(cod1Actors->defaults.lifeWords,1,264,values)==264);
    if(fault==4){
        ++cod1EntityGeneration[145];
        cod1Actors[1].owner.generation=cod1Sentients[1].owner.generation=10;
    }
    if(fault==5){
        cod1PathEntities[145].entity=cod1Actors[1].owner;
        cod1PathEntities[145].present=1;cod1PathEntities[145].birth=3;
    }
    if(fault==7)cod1Actors[1].serial=cod1Sentients[1].serial=44;
    if(fault==9)cod1Actors[1].nativeData.entity.nativeEntityFlags&=~0x4000u;
    ++observed;
}
static void CheckRestored(void){
    CHECK(ends==1 && G_Cod1ActorReserveSettled());
    CHECK(g_entities[144].s.groundEntityNum==(fault==8?145:fault==1?ENTITYNUM_WORLD:ENTITYNUM_NONE));
    CHECK(!cod1Actors->contacts.hit.ref.epoch && !cod1Actors->contacts.ground.ref.epoch);
}
'''+f[f.index('static void Facing(void)'): ]
f=f.replace('StartProbe(backend,control,','StartProbe(backend,fault,')
f=f.replace('    if(value==5)', '''    if(value>=10){
        int nohit=fault==0 || fault==1 || fault==6 || fault==8;
        int expected[]={fault==8?12:fault==1?11:10,nohit?13:(fault==3 || fault==9 || fault==10)?14:15,
                        270,16,17,18,19};
        if(marks==2 && nohit)++marks;
        CHECK(observed && marks<7 && ends==(marks>=4) && value==expected[marks]);
        ++marks;
        return 1;
    }
    if(value==5)''')
f=f.replace('const char *why="PredictOriginAndAngles publication refused";','const char *why=fault==6?"getHitYaw without a hit":"Actor contact owner unavailable";')
f=f.replace('int which,tests[]={0,1,2,8,13,14,17,18,19};','''int which,tests[]={0,1,2,3,4,5,6,7,8,9,10};
    float xy[][2]={{0,0},{1,0},{-1,0},{0,1},{1,1},{-1,1},{-1,-1},{1,-1},{3,4},{-4,-3},{-1,1e-8f}};
    for(which=0;which<11;which++){
        float a=ActorContactYaw(xy[which][0],xy[which][1]);
        unsigned bits;
        memcpy(&bits,&a,4);
        printf("yaw=%u\\n",bits);
    }''').replace('which<9','which<11')
f=f[:f.index('        CHECK(failed==(fault')]+'''        CHECK(failed==(fault==4 || fault==5 || fault==6 || fault==7));
        CHECK(starts==1 && cut && !gscPredictionCall && !live && !cod1GraphBusy);
        CHECK(observed && wake==1 && groundWake==(fault==1 || fault==8));
        if(failed)CHECK(!ends && steps==2 && visits==2 && marks==(fault==6?4:1));
        else CHECK(ends==1 && steps==3 && visits==4 && marks==7 && G_Cod1ActorReserveSettled());
        printf("backend=%d case=%d reads=%d marks=%d wake=%d refusal=%d\\n",
               backend,fault,reads,marks,groundWake,failed);
'''+f[f.index('        G_Cod1NodeGraphStageClear();\n        g_frameSliceStage'): ]
f=f.replace('PASS movement and ground notification','PASS Actor contact reads')
for name,data in [('frame_probe.c',f.encode()),('session_probe.c',s.encode()),('input.local',clip)]:
    path=w/name
    if path.exists():assert path.read_bytes()==data
    else:path.write_bytes(data)
