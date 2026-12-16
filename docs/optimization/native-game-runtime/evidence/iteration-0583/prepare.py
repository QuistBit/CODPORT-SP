from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0583')
prev=w.parent/'iteration-0582'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0582/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0584' and b['source']['after']['sha256']=='d8c2a3c6b293975a47ec76b9d301bf5e4348509615536380833d80f0ca13fc7a'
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
assert aggregate(before)==b['source']['after'] and len(before)==1942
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
 ("    uint32_t count,spawner;",
  "    uint32_t count,spawner;\n    GscEntityRef owner;\n    cod1NativeStaticText_t exportName,scriptNoteworthy;"))
edit('src/game/gsc_host/g_cod1_entity_native_static.inc',
 ("int extrasPresent,sourceCertified,everChanged,published,projected;",
  "int extrasPresent,sourceCertified,everChanged,published,projected,bspNames;"),
 ("return !record||(!record->everChanged&&!record->published&&!record->projected);",
  "return !record||(!record->everChanged&&!record->published&&!record->projected&&!record->bspNames);"),
 ("    if(!record || !record->extrasPresent){",
  "    if(!record || (!record->extrasPresent&&!record->bspNames)){"),
 ("    old=NativeStaticFind(&ref);\n    if(old)copy=*old;",
  "    old=NativeStaticFind(&ref);\n    if(old&&old->bspNames)return 0;\n    if(old)copy=*old;"))
edit('src/game/gsc_host/g_cod1_placed_actor_intake.inc',
 ("int G_Cod1BspFieldsStage(",
  "/* Two native type-4 tokens, separate from declaration-backed VM values.\n * A partial BSP capture never certifies the entire native source of a clone. */\nstatic int OrdinaryBspNameMatches(const cod1NativeStaticText_t *a,const cod1NativeStaticText_t *b){\n    return NativeStaticTextValid(a)&&a->present==b->present&&\n        (!a->present||!strcmp(a->text,b->text));\n}\nstatic int OrdinaryBspNamesValid(const GscEntityRef *ref,const cod1BspEntityRecord_t *record){\n    const cod1EntityNativeStaticRecord_t *row=NativeStaticFind(ref);\n    if(!ActorRefEqual(ref,&record->owner)||!NativeStaticTextValid(&record->exportName)||\n       !NativeStaticTextValid(&record->scriptNoteworthy))return 0;\n    if(!row)return 1;\n    if(row->bspNames)return 0;\n    return !row->extrasPresent||\n        (OrdinaryBspNameMatches(&row->stored.exportName,&record->exportName)&&\n         OrdinaryBspNameMatches(&row->stored.scriptNoteworthy,&record->scriptNoteworthy));\n}\nstatic int OrdinaryBspPublishNames(const GscEntityRef *ref,const cod1BspEntityRecord_t *record){\n    cod1EntityNativeStaticRecord_t *row=cod1EntityNativeStatic+ref->slot;\n    /* No trap between validation, VM-field commit and this publication. */\n    if(!ActorRefEqual(&row->owner,ref)){\n        if(row->owner.epoch)memset(row,0,sizeof(*row));\n        row->owner=*ref;\n    }\n    if(!row->extrasPresent){\n        NativeStaticTextCopy(&row->stored.exportName,&record->exportName);\n        NativeStaticTextCopy(&row->stored.scriptNoteworthy,&record->scriptNoteworthy);\n    }\n    row->bspNames=1;\n    return 1;\n}\nint G_Cod1BspFieldsStage("),
 ("        if(!(entity->spawnflags&1))return 1;\n        if(!entity->classname||strncmp(entity->classname,\"actor_\",6))return 0;\n        record->spawner=1;\n    }\n    record->epoch=ref->epoch;record->receipt=cod1OrdinaryBsp.receipt;\n    for(i=0;i<level.numSpawnVars;i++){\n        const char *key=level.spawnVars[i][0],*value=level.spawnVars[i][1];\n        if(!PlacedTokenBytes(key,&keyBytes)||!PlacedTokenBytes(value,&valueBytes)||\n           !OrdinaryBspParse(key,value,ref,record))return 0;",
  "        if(!entity->classname||strncmp(entity->classname,\"actor_\",6))return 0;\n        record->spawner=(entity->spawnflags&1)!=0;\n    }\n    record->epoch=ref->epoch;record->receipt=cod1OrdinaryBsp.receipt;record->owner=*ref;\n    memset(&record->exportName,0,sizeof(record->exportName));\n    memset(&record->scriptNoteworthy,0,sizeof(record->scriptNoteworthy));\n    for(i=0;i<level.numSpawnVars;i++){\n        const char *key=level.spawnVars[i][0],*value=level.spawnVars[i][1];\n        cod1NativeStaticText_t *native=NULL;\n        if(!PlacedTokenBytes(key,&keyBytes)||!PlacedTokenBytes(value,&valueBytes))return 0;\n        if(PlacedTextEqual(key,\"script_noteworthy\"))native=&record->scriptNoteworthy;\n        else if(PlacedTextEqual(key,\"export\"))native=&record->exportName;\n        if(native){\n            if(!PlacedPlainText(value)||!NativeStaticTextCapture(value,native))return 0;\n        }else if((!actor||record->spawner)&&!OrdinaryBspParse(key,value,ref,record))return 0;"),
 ("    if(!record->count)return 1;\n    for(i=0;i<record->count;i++)if(!ActorRefEqual",
  "    if(!OrdinaryBspNamesValid(ref,record))return 0;\n    if(!record->count)return OrdinaryBspPublishNames(ref,record);\n    for(i=0;i<record->count;i++)if(!ActorRefEqual"),
 ("    cod1OrdinaryBsp.count=needed;return 1;",
  "    cod1OrdinaryBsp.count=needed;return OrdinaryBspPublishNames(ref,record);"))
edit('src/game/gsc_host/g_cod1_entity_host.c',
 ("static int EntityLookup( void *user,",
  "/* GAME 41EC0 / 41FB0 compare a nonzero type-4 token. The port owns\n * the spelling instead of an intern ID. Only a selected and consumed BSP\n * batch proves coverage of ordinary allocations for the two extra names. */\ntypedef enum {\n    C1_LOOKUP_NONE,C1_LOOKUP_CLASS,C1_LOOKUP_NAME,C1_LOOKUP_TARGET,\n    C1_LOOKUP_EXPORT,C1_LOOKUP_NOTE\n} C1LookupField;\nstatic C1LookupField EntitySearchField(const char *field){\n    if(!strcmp(field,\"classname\"))return C1_LOOKUP_CLASS;\n    if(!strcmp(field,\"targetname\"))return C1_LOOKUP_NAME;\n    if(!strcmp(field,\"target\"))return C1_LOOKUP_TARGET;\n    if(!strcmp(field,\"export\"))return C1_LOOKUP_EXPORT;\n    if(!strcmp(field,\"script_noteworthy\"))return C1_LOOKUP_NOTE;\n    return C1_LOOKUP_NONE;\n}\nstatic int EntitySearchReady(C1LookupField field){\n    if(field==C1_LOOKUP_NONE)return 0;\n    if(field!=C1_LOOKUP_EXPORT&&field!=C1_LOOKUP_NOTE)return 1;\n    return cod1EntityReady&&!level.spawning&&!level.restarted&&cod1OrdinaryBsp.consumed&&\n        OrdinaryBspCurrent(cod1EntityEpoch,cod1OrdinaryBsp.receipt);\n}\n/* 1 match, 0 absent or different, -1 inconsistent storage. Never adopt\n * a stale row. Vehicle script handoff changes only the returned generation. */\nstatic int EntitySearchMatches(unsigned slot,C1LookupField field,const char *name){\n    const gentity_t *e=g_entities+slot;\n    const char *text;\n    if(!e->inuse)return 0;\n    if(field==C1_LOOKUP_CLASS)text=e->classname;\n    else if(field==C1_LOOKUP_NAME)text=e->targetname;\n    else if(field==C1_LOOKUP_TARGET)text=e->target;\n    else {\n        const cod1EntityNativeStaticRecord_t *row=cod1EntityNativeStatic+slot;\n        const cod1NativeStaticText_t *value;\n        if(row->owner.epoch!=cod1EntityEpoch||row->owner.generation!=cod1EntityGeneration[slot]||\n           (!row->extrasPresent&&!row->bspNames))return 0;\n        if(row->owner.slot!=slot)return -1;\n        value=field==C1_LOOKUP_EXPORT?&row->stored.exportName:&row->stored.scriptNoteworthy;\n        if(!NativeStaticTextValid(value))return -1;\n        text=value->present?value->text:NULL;\n    }\n    return text&&!strcmp(text,name);\n}\nstatic int EntityLookup( void *user,"),
 ("    int i, match = -1, classname;",
  "    int i, match = -1;\n    C1LookupField selected;"),
 ("    classname=!strcmp(field,\"classname\");\n    if ( !classname && strcmp( field, \"targetname\" ) ) {",
  "    selected=EntitySearchField(field);\n    if ( !EntitySearchReady(selected) ) {"),
 ("        const gentity_t *ent = &g_entities[i];\n        const char *text=classname?ent->classname:ent->targetname;\n        if ( !ent->inuse || !text || strcmp( text, name ) ) continue;",
  "        int foundHere=EntitySearchMatches((unsigned)i,selected,name);\n        if(foundHere<0){EntityError(error,size,\"getent string field has no bounded value\");return 0;}\n        if(!foundHere)continue;"),
 ("    size_t fieldOffset;",
  "    C1LookupField selected;"),
 ("    if ( !strcmp( field, \"classname\" ) ) {\n        fieldOffset = offsetof(gentity_t,classname);\n    } else if ( !strcmp( field, \"targetname\" ) ) {\n        fieldOffset = offsetof(gentity_t,targetname);\n    } else if ( !strcmp( field, \"target\" ) ) {\n        fieldOffset = offsetof(gentity_t,target);\n    } else {\n        EntityError( error, size, \"getentarray supports classname, targetname and target\" );\n        return 0;\n    }\n",
  "    selected=EntitySearchField(field);\n    if(!EntitySearchReady(selected)){\n        EntityError(error,size,\"getentarray field is outside the selected native string-field domain\");\n        return 0;\n    }\n"),
 ("        const gentity_t *ent = &g_entities[i];\n        const char *value = *(char * const *)((const char *)ent + fieldOffset);\n        if ( !ent->inuse || !value || strcmp( value, copiedName ) ) continue;\n        if ( matches == capacity",
  "        int found=EntitySearchMatches((unsigned)i,selected,copiedName);\n        if(found<0){failure=\"collection string field has no bounded value\";goto done;}\n        if(!found)continue;\n        if ( matches == capacity"),
 ("        const gentity_t *ent = &g_entities[i];\n        const char *value = *(char * const *)((const char *)ent + fieldOffset);\n        if ( !ent->inuse || !value || strcmp( value, copiedName ) ) continue;\n        if ( seen >= matches",
  "        int found=EntitySearchMatches((unsigned)i,selected,copiedName);\n        if(found<0){failure=\"collection string field has no bounded value\";goto done;}\n        if(!found)continue;\n        if ( seen >= matches"),
 ("         !EntityCollectionMode( epoch, entityCount, &capturedMode ) ) goto done;",
  "         !EntityCollectionMode( epoch, entityCount, &capturedMode ) || !EntitySearchReady(selected) ) goto done;"),
 ("/* R93 getentarray is a separate capability. The original scripts require\n * targetname and classname; this does not broaden the legacy getent lookup.\n * Exact comparison and ascending slot order are bounded restoration policy,\n * not a recovered retail VM ordering/field ABI. All pointers stay local. */",
  "/* R93 retains its own reentry and membership checks. Both lookups use\n * the same field projection and preserve the original ascending slot scan. */"))
revision_headers=json.loads(prior(581,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
