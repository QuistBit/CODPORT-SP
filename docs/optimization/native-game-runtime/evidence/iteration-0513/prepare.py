from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0513')
prev=w.parent/'iteration-0512'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0512/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1938
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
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
edit(v+'gsc_fixture.h',before_line('int gsc_runtime_select_map_animation_namespace(',inc('map-api.inc')))
prefix='typedef struct {uint64_t identity,runtime_identity;const GscProgram *program;GscMapExecutionCertificate map_certificate;\n DynamicActorIndex actorIndex;'
edit(v+'gsc_fixture.c',(prefix,prefix.replace('struct {','struct GscBoundMap {').replace(' DynamicActorIndex',' GscBoundMap **boundOwner;uint64_t boundProgram;int selecting;\n DynamicActorIndex')))
check='''    if(bound){
        if(!map||!*bound||(*bound)->boundOwner!=bound||(*bound)->selecting||
           !bound_map_current(*bound,r->program,map)||runtime_private_overlap(r,bound,sizeof(*bound))||
           runtime_private_overlap(r,*bound,sizeof(**bound))||
           runtime_private_overlap(r,(*bound)->actorIndex.cells,5u*(*bound)->actorIndex.stride*sizeof(uint16_t)))return 0;
        for(n=0;n<animation_namespace_count(r->program);n++){
            const GscAnimationCatalog*c=catalogs[n];
            if(runtime_private_overlap(r,c,sizeof(*c))||Cod1ModelStringOverlap(c,sizeof(*c),descriptor,descriptor_size))return 0;
        }
        staged=*bound;scoped=0;staged->selecting=1;goto install;
    }
'''
transfer='''    if(bound){
        if(*bound!=staged||staged->boundOwner!=bound||!staged->selecting||staged->program!=r->program||
           staged->boundProgram!=gsc_runtime_program_identity(r)||staged->identity||staged->runtime_identity||
           staged->map_certificate.receipt!=certificate.receipt||staged->map_certificate.current!=certificate.current)goto refused;
        *bound=NULL;staged->boundOwner=NULL;staged->boundProgram=0;staged->selecting=0;staged->runtime_identity=runtime_identity;
    }
'''
edit(v+'gsc_vm_animation_namespace.inc',
 before_line('static int animation_namespace_select_full(',inc('bound.inc')+'\n'),
 ('*wire,const GscMapAnimationNamespaceSelection *map){','*wire,const GscMapAnimationNamespaceSelection *map,GscBoundMap**bound){'),
 before_line('    staged=GSC_RUNTIME_CALLOC(1,sizeof(*staged));',check),
 ('''    }else for(n=0;n<r->program->expr_count;n++)if(!animation_namespace_bind_atom(r->program,catalogs,staged,n))goto refused;
    if(r->program->entity_tree_selected&&!dynamic_tree_definitions(staged,catalogs))goto refused;''',
 '''        if(r->program->entity_tree_selected&&!dynamic_tree_definitions(staged,catalogs))goto refused;
    }else if(!animation_namespace_whole(staged,catalogs))goto refused;
install:'''),
 before_line('    staged->identity=++serial;',transfer),
 ('refused:if(staged)dynamic_actor_release','refused:\n    if(bound){if(staged)staged->selecting=0;return 0;}\n    if(staged)dynamic_actor_release'),
 ('animation_namespace_select_full(r,input,wire,NULL);','animation_namespace_select_full(r,input,wire,NULL,NULL);'),
 ('animation_namespace_select_full(r,NULL,NULL,input);}', '''animation_namespace_select_full(r,NULL,NULL,input,NULL);}
int gsc_runtime_accept_bound_map(GscRuntime*r,const GscMapAnimationNamespaceSelection*input,GscBoundMap**owner){
    return owner&&*owner&&animation_namespace_select_full(r,NULL,NULL,input,owner);
}'''))
anchor='GscAnimationCatalogEntry *gsc_session_copy_prepared_actor_catalog('
edit(v+'gsc_session.h',before_line(anchor,'GscActorLeafSelection gsc_session_prepared_actor_leaves(GscSession*,uint64_t,uint64_t,GscMapExecutionCertificate,size_t);\n'))
edit(v+'gsc_session.c',
 before_line('    gsc_program_free(s->program); s->program = NULL;', '    gsc_bound_map_free(&s->boundMap);\n'),
 ('GscMapAnimationNames map_animation_names;','GscMapAnimationNames map_animation_names;GscBoundMap *boundMap;'),
 ('s->map_animation_names.count?gsc_runtime_select_map_animation_namespace(s->runtime,&mapSelection):',
  's->map_animation_names.count?(s->boundMap?gsc_runtime_accept_bound_map(s->runtime,&mapSelection,&s->boundMap):gsc_runtime_select_map_animation_namespace(s->runtime,&mapSelection)):'))
edit(v+'gsc_session_animation_namespace.inc',
 ('return s&&(session_map_validation_private(p,n)||','return s&&(gsc_bound_map_overlap(s->boundMap,p,n)||session_map_validation_private(p,n)||'),
 before_line(anchor,inc('session.inc')))
edit('src/game/g_cod1_actor_bootstrap.h',before_line('GscAnimationCatalogEntry *G_Cod1GscPreparedBankCopy(',
 'GscActorLeafSelection G_Cod1GscPreparedActorLeaves(const cod1ActorBankOwner_t*,size_t);\n'))
edit(h+'g_cod1_gsc_test.c',before_line('static int GscLoadPlacedBanks(void){',inc('game.inc')))
edit(h+'g_cod1_actor_locomotion_resources.inc',
 before_line(' C1LocoResources*r=&cod1LocoResources,*v=NULL;', ''' GscActorLeafSelection selected={0};
 _Static_assert(C1GA_COUNT-1<=GSC_ANIMATION_CATALOG_CAPACITY,"generic_human catalog exceeds selection");
'''),
 before_line(' root=ActorGenericOrdinal("walk_and_run_loops");if(!root', ''' if(b){
  selected=G_Cod1GscPreparedActorLeaves(b,C1GA_COUNT-1);
  if(selected.program!=b->program||!selected.source||!selected.definition||!selected.nodes||selected.declared!=C1GA_COUNT-1||
     !ActorGenericMapMatches(b)||!ActorPlacedFileCurrent()||r->epoch||r->busy||cod1LocoStage||r->revision!=revision||
     epoch!=cod1EntityEpoch||!level.spawning||level.restarted||!cod1EntityActive)return 0;
 }
'''),
 ('&&i!=892)continue;','&&i!=892&&\n     !(b&&(selected.leaves[(i-1)>>5]&(UINT32_C(1)<<((i-1)&31)))))continue;'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==9,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
