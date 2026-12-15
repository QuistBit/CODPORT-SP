from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0555')
prev=w.parent/'iteration-0554'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0554/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0556' and b['source']['after']['sha256']=='dffec763ecace6c848f532a3c745c4afaa615911dbff4a9458e4dec8c0194c24'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1939
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit('src/game/g_cod1_entity_host.h',
 ("void G_Cod1EntityMapReady( void );",
  "void G_Cod1EntityMapReady( void );\n#if defined(GSC_BSP_ENTITY_FIELDS)\n/* Ordinary BSP intake is selected only by the early composed map program.\n * The record is local to one class dispatch. */\ntypedef struct {\n    uint64_t epoch,receipt;\n    uint32_t count;\n    GscBspEntityField fields[GSC_ENTITY_INITIAL_FIELDS_MAX];\n} cod1BspEntityRecord_t;\nint G_Cod1BspFieldsBegin(void);\nint G_Cod1BspFieldsStage(const GscEntityRef *,int,cod1BspEntityRecord_t *);\nint G_Cod1BspFieldsCommit(const GscEntityRef *,const cod1BspEntityRecord_t *);\nint G_Cod1BspFieldsTake(GscBspEntityBatch *);\n#endif"))
edit('src/game/gsc_host/g_cod1_placed_actor_intake.inc',
 ("static void ActorPlacedFieldsReset(void) {",
  "static struct {\n    GscBspEntityField *fields;\n    uint64_t epoch,receipt;\n    uint32_t count,capacity;\n    int consumed;\n} cod1OrdinaryBsp;\nstatic void ActorPlacedFieldsReset(void) {"),
 ("    memset(cod1PlacedActors,0,sizeof(cod1PlacedActors));",
  "    free(cod1OrdinaryBsp.fields);memset(&cod1OrdinaryBsp,0,sizeof(cod1OrdinaryBsp));\n    memset(cod1PlacedActors,0,sizeof(cod1PlacedActors));"),
 ("static int PlacedInt32(const char *text,int32_t *out) {",
  "/* 20040f70 handles the native names first. Only the remaining keys go\n * through the map's mounted declaration table. 20040ef0 passes the raw\n * string or the CRT numeric prefix, including zero on no conversion. */\nstatic int OrdinaryBspCurrent(uint64_t epoch,uint64_t receipt){\n    return epoch&&epoch==cod1OrdinaryBsp.epoch&&receipt&&receipt==cod1OrdinaryBsp.receipt&&\n        receipt==cod1BspTextReceipt&&epoch==cod1BspTextEpoch&&\n        cod1BspDeclarations.current==BspOwnedDeclarationCurrent&&PlacedDeclarationsCurrent(receipt,epoch);\n}\nint G_Cod1BspFieldsBegin(void){\n    if(cod1OrdinaryBsp.epoch||!level.spawning||level.restarted||cod1EntityReady||\n       !cod1BspTextReceipt||cod1BspDeclarations.current!=BspOwnedDeclarationCurrent||\n       !PlacedDeclarationsCurrent(cod1BspTextReceipt,cod1EntityEpoch))return 0;\n    cod1OrdinaryBsp.epoch=cod1EntityEpoch;cod1OrdinaryBsp.receipt=cod1BspTextReceipt;\n    return 1;\n}\nstatic int OrdinaryBspParse(const char *key,const char *value,const GscEntityRef *ref,cod1BspEntityRecord_t *record){\n    const cod1BspFieldDeclaration_t *decl;GscBspEntityField *field;uint32_t i;\n    if(PlacedNativeKey(key))return 1;\n    for(i=0;i<cod1BspDeclarations.count;i++)if(PlacedTextEqual(key,cod1BspDeclarations.fields[i].name))break;\n    if(i==cod1BspDeclarations.count)return 1;\n    decl=&cod1BspDeclarations.fields[i];\n    for(i=0;i<record->count;i++)if(!strcmp(record->fields[i].name,decl->name))break;\n    if(i>=GSC_ENTITY_INITIAL_FIELDS_MAX)return 0;\n    if(i==record->count)record->count++;\n    field=&record->fields[i];memset(field,0,sizeof(*field));field->owner=*ref;\n    if(strlen(decl->name)>=sizeof(field->name))return 0;\n    strcpy(field->name,decl->name);field->value.type=decl->type;\n    switch(decl->type){\n    case 1:\n        if(strlen(value)>=sizeof(field->value.string))return 0;\n        strcpy(field->value.string,value);return 1;\n    case 4:\n        field->value.number=(float)atof(value);return isfinite(field->value.number)!=0;\n    case 5:\n        field->value.integer=atoi(value);return 1;\n    default:return 0;\n    }\n}\nint G_Cod1BspFieldsStage(const GscEntityRef *ref,int actor,cod1BspEntityRecord_t *record){\n    int i;size_t keyBytes,valueBytes;\n    if(!record)return 0;\n    record->epoch=record->receipt=0;record->count=0;\n    if(!cod1OrdinaryBsp.epoch||actor)return 1;\n    if(!ref||!OrdinaryBspCurrent(ref->epoch,cod1OrdinaryBsp.receipt)||cod1OrdinaryBsp.consumed||\n       !level.spawning||level.restarted||cod1EntityReady||!G_Cod1EntitySameAllocation(ref)||\n       level.numSpawnVars<0||level.numSpawnVars>MAX_SPAWN_VARS)return 0;\n    record->epoch=ref->epoch;record->receipt=cod1OrdinaryBsp.receipt;\n    for(i=0;i<level.numSpawnVars;i++){\n        const char *key=level.spawnVars[i][0],*value=level.spawnVars[i][1];\n        if(!PlacedTokenBytes(key,&keyBytes)||!PlacedTokenBytes(value,&valueBytes)||\n           !OrdinaryBspParse(key,value,ref,record))return 0;\n    }\n    return 1;\n}\nint G_Cod1BspFieldsCommit(const GscEntityRef *ref,const cod1BspEntityRecord_t *record){\n    uint32_t i,needed,capacity;GscBspEntityField *grown;\n    if(!record)return 0;\n    if(!record->epoch)return record->count==0;\n    if(!ref||record->count>GSC_ENTITY_INITIAL_FIELDS_MAX||record->epoch!=ref->epoch||\n       !OrdinaryBspCurrent(record->epoch,record->receipt)||cod1OrdinaryBsp.consumed||\n       !level.spawning||level.restarted||cod1EntityReady||!G_Cod1EntitySameAllocation(ref))return 0;\n    if(!record->count)return 1;\n    for(i=0;i<record->count;i++)if(!ActorRefEqual(ref,&record->fields[i].owner))return 0;\n    needed=cod1OrdinaryBsp.count+record->count;\n    if(needed>GSC_STATE_FIELD_OWNED_LIMIT)return 0;\n    if(needed>cod1OrdinaryBsp.capacity){\n        capacity=cod1OrdinaryBsp.capacity?cod1OrdinaryBsp.capacity:128;\n        while(capacity<needed)capacity*=2;\n        grown=realloc(cod1OrdinaryBsp.fields,capacity*sizeof(*grown));if(!grown)return 0;\n        cod1OrdinaryBsp.fields=grown;cod1OrdinaryBsp.capacity=capacity;\n    }\n    memcpy(cod1OrdinaryBsp.fields+cod1OrdinaryBsp.count,record->fields,record->count*sizeof(*grown));\n    cod1OrdinaryBsp.count=needed;return 1;\n}\nstatic int OrdinaryBspBatchCurrent(const GscBspEntityBatch *batch){\n    uint32_t i;\n    if(!batch||!cod1EntityReady||level.spawning||level.restarted||!cod1OrdinaryBsp.consumed||\n       !OrdinaryBspCurrent(batch->epoch,batch->receipt)||batch->fields!=cod1OrdinaryBsp.fields||\n       batch->count!=cod1OrdinaryBsp.count||batch->current!=OrdinaryBspBatchCurrent)return 0;\n    for(i=0;i<batch->count;i++)if(!G_Cod1EntitySameAllocation(&batch->fields[i].owner))return 0;\n    return 1;\n}\nint G_Cod1BspFieldsTake(GscBspEntityBatch *out){\n    uint32_t i,n=0;\n    if(!out||!cod1EntityReady||level.spawning||level.restarted||cod1OrdinaryBsp.consumed||\n       !OrdinaryBspCurrent(cod1OrdinaryBsp.epoch,cod1OrdinaryBsp.receipt))return 0;\n    cod1OrdinaryBsp.consumed=1;\n    /* Entity removal before deferred start drops its script object. Do not\n     * rebind an old field to a new allocation at the same slot. */\n    for(i=0;i<cod1OrdinaryBsp.count;i++){\n        GscBspEntityField *field=&cod1OrdinaryBsp.fields[i];\n        if(!G_Cod1EntitySameAllocation(&field->owner))continue;\n        if(n!=i)cod1OrdinaryBsp.fields[n]=*field;\n        n++;\n    }\n    cod1OrdinaryBsp.count=n;\n    out->epoch=cod1OrdinaryBsp.epoch;out->receipt=cod1OrdinaryBsp.receipt;out->count=n;\n    out->fields=cod1OrdinaryBsp.fields;out->current=OrdinaryBspBatchCurrent;\n    return OrdinaryBspBatchCurrent(out);\n}\nstatic int PlacedInt32(const char *text,int32_t *out) {"))
edit('src/game/g_spawn.c',
 ("        {int spawned=G_CallSpawn(ent);",
  "        {int spawned;cod1BspEntityRecord_t fields;\n         if(!G_Cod1BspFieldsStage(&owner,cod1ActorRecordActive!=0,&fields)){G_Error(\"CoD1 ordinary BSP field intake refused\");return;}\n         spawned=G_CallSpawn(ent);"),
 ("         if(!spawned&&captured&&G_Cod1EntitySameAllocation(&owner))G_FreeEntity(ent);}",
  "         if(spawned&&G_Cod1EntitySameAllocation(&owner)&&!G_Cod1BspFieldsCommit(&owner,&fields)){G_Error(\"CoD1 ordinary BSP field allocation changed\");return;}\n         if(!spawned&&captured&&G_Cod1EntitySameAllocation(&owner))G_FreeEntity(ent);}"))
edit('src/game/gsc_host/g_cod1_gsc_test.c',
 ("static int gscVehicleFramesSelected;",
  "static int gscVehicleFramesSelected;\nstatic int gscOrdinaryBspSelected;"),
 ("    gscVehicleFramesSelected=0;",
  "    gscVehicleFramesSelected=0;\n    gscOrdinaryBspSelected=0;"),
 ("            if(!GscProgramSelectDamage()){",
  "            if(!G_Cod1BspFieldsBegin()){G_Printf(\"[Campaign] BSP declaration owner refused\\n\");GscTestDrop();GscTestLeave();return;}\n            gscOrdinaryBspSelected=1;\n            if(!GscProgramSelectDamage()){"),
 ("        started = gsc_session_start(gscTestSession, gscTestId, (int64_t)levelTime, error, sizeof(error));",
  "        if(gscOrdinaryBspSelected){\n            GscBspEntityBatch batch={0};\n            if(!G_Cod1BspFieldsTake(&batch)){\n                Q_strncpyz(error,\"BSP field owner expired before start\",sizeof(error));started=0;\n            }else{\n                G_Printf(\"[Campaign] prepared %u ordinary BSP script fields\\n\",batch.count);\n                started=gsc_session_start_with_bsp_fields(gscTestSession,gscTestId,(int64_t)levelTime,&batch,error,sizeof(error));\n            }\n        }else started = gsc_session_start(gscTestSession, gscTestId, (int64_t)levelTime, error, sizeof(error));"))
edit(v+'gsc_fixture.h',
 ("int gsc_runtime_commit_bsp_promotion(GscRuntime *);",
  "int gsc_runtime_commit_bsp_promotion(GscRuntime *);\n#define GSC_BSP_ENTITY_FIELDS 1\n/* Authored, non-native fields transfer once, before the first script.\n * The provider retains the batch during this synchronous call only. */\ntypedef struct {\n    GscEntityRef owner;\n    char name[128];\n    GscStringCastValue value;\n} GscBspEntityField;\ntypedef struct GscBspEntityBatch {\n    uint64_t epoch,receipt;\n    uint32_t count;\n    const GscBspEntityField *fields;\n    int (*current)(const struct GscBspEntityBatch *);\n} GscBspEntityBatch;\nint gsc_runtime_import_bsp_fields(GscRuntime *,const GscBspEntityBatch *);"))
edit(v+'gsc_vm_bsp_construction.inc',
 ("int gsc_runtime_commit_bsp_promotion(GscRuntime*r){",
  "/* A single pre-script transaction. Copy all values before invoking a\n * validator. No foreign call between final owner proof and publication. */\nint gsc_runtime_import_bsp_fields(GscRuntime *r,const GscBspEntityBatch *source){\n    GscBspEntityBatch b;StateField *staged;Value entity={0};\n    uint32_t i,j;int n,ok=0;\n    if(!r||!source||r->error[0]||r->started||r->bsp_construction_only||r->advancing||\n       r->executing_task||r->entity_sequence_busy||r->entity_prepare_busy||r->entity_certificate_busy||\n       r->entity_field_busy||r->entity_method_busy||r->state_arena_busy||!r->state_enabled||\n       !r->entity_fields_enabled||!r->entities.validate||gsc_active_threads(r)||\n       runtime_private_overlap(r,source,sizeof(*source)))return 0;\n    b=*source;\n    if(!b.epoch||!b.receipt||!b.current||b.count>GSC_STATE_FIELD_OWNED_LIMIT||\n       (b.count&&(!b.fields||runtime_private_overlap(r,b.fields,b.count*sizeof(*b.fields))))||\n       !state_fields_can_fit(r,b.count))return 0;\n    if(!b.count)return b.current(&b)==1&&!r->error[0];\n    staged=state_storage_allocate(r,b.count,sizeof(*staged),0);if(!staged)return 0;\n    if(b.current(&b)!=1||r->error[0])goto done;\n    for(i=0;i<b.count;i++){\n        const GscBspEntityField *in=b.fields+i;StateField *dst=staged+i;\n        if(in->owner.epoch!=b.epoch||!in->owner.generation||!memchr(in->name,0,sizeof(in->name))||\n           !in->name[0]||strlen(in->name)>=sizeof(dst->name)||control_metadata_name(in->name)||\n           control_property_descriptor(r->program,in->name)>=0||\n           (in->value.type!=1&&in->value.type!=4&&in->value.type!=5)||\n           !entity_field_import(&in->value,&dst->value))goto done;\n        dst->used=1;dst->owner_kind=V_ENTITY;dst->owner=in->owner;strcpy(dst->name,in->name);\n        for(j=0;j<i;j++)if(state_ref_equal(&staged[j].owner,&dst->owner)&&\n            control_field_equal(staged[j].name,dst->name))goto done;\n    }\n    if(!state_fields_reserve_free(r,b.count,0))goto done;\n    entity.kind=V_ENTITY;\n    for(i=0;i<b.count;i++){\n        entity.entity=staged[i].owner;\n        if(state_entity_live(r,&entity.entity)!=1||\n           entity_field_classify(r,&entity.entity,staged[i].name,0)!=GSC_ENTITY_FIELD_DYNAMIC||\n           state_field_index(r,&entity,staged[i].name)>=0)goto done;\n    }\n    if(b.current(&b)!=1||r->error[0]||r->started||r->executing_task||\n       state_fields_unused_up_to(r,b.count)!=b.count)goto done;\n    for(i=0,n=0;i<b.count;i++){\n        while(r->state_fields[n].used)n++;\n        state_field_publish(r,n++,staged+i);\n    }\n    ok=1;\ndone:\n    if(!state_storage_free(r,staged))return 0;\n    return ok&&!r->error[0];\n}\n\nint gsc_runtime_commit_bsp_promotion(GscRuntime*r){"))
edit(v+'gsc_session.h',
 ("int gsc_session_start(GscSession *, uint64_t session_id, int64_t host_now_ms,",
  "int gsc_session_start_with_bsp_fields(GscSession *,uint64_t,int64_t,const GscBspEntityBatch *,char *,size_t);\nint gsc_session_start(GscSession *, uint64_t session_id, int64_t host_now_ms,"))
edit(v+'gsc_session.c',
 ("int gsc_session_start(GscSession *s, uint64_t id, int64_t now, char *err, size_t cap) {",
  "static int session_start_with_fields(GscSession *s,uint64_t id,int64_t now,const GscBspEntityBatch *bsp,char *err,size_t cap) {"),
 ("    s->shellshock_initial_window=s->shellshock_enabled;",
  "    if(bsp){\n        if(!s->actor_bootstrap_enabled||s->actor_bootstrap.placed_cohort||!s->actor_construct_complete||\n           !s->script_roots_enabled||!s->script_roots_ready||!s->entities_enabled||\n           bsp->epoch!=s->actor_bootstrap.map_certificate.receipt||\n           !gsc_runtime_import_bsp_fields(s->runtime,bsp)||s->abort_requested||\n           !session_script_roots_current(s)||!session_script_roots_cache_current(s)||\n           !session_animation_resources_current(s))\n            return session_failed(s,\"ordinary BSP script field ownership or value refused\",err,cap);\n    }\n    s->shellshock_initial_window=s->shellshock_enabled;"),
 ("int gsc_session_advance(GscSession *s, uint64_t id, int64_t now, char *err, size_t cap) {",
  "int gsc_session_start(GscSession *s,uint64_t id,int64_t now,char *err,size_t cap){\n    return session_start_with_fields(s,id,now,NULL,err,cap);\n}\nint gsc_session_start_with_bsp_fields(GscSession *s,uint64_t id,int64_t now,\n    const GscBspEntityBatch *bsp,char *err,size_t cap){\n    if(!bsp)return session_reject(err,cap,\"missing BSP script fields\");\n    return session_start_with_fields(s,id,now,bsp,err,cap);\n}\nint gsc_session_advance(GscSession *s, uint64_t id, int64_t now, char *err, size_t cap) {"))
revision_headers=json.loads(prior(548,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==8,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
