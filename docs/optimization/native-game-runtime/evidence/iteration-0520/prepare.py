from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0520')
prev=w.parent/'iteration-0519'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0519/BUILD_INPUTS.json').read_bytes())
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
g='src/game/'
cg='src/cgame/'
edit(v+'gsc_session.c',
    ('||s->player_normal_health_enabled||s->player_max_ammo_enabled)',
     '||s->player_normal_health_enabled||s->player_max_ammo_enabled||s->player_viewmodel_enabled)'),
    ('s->player_max_ammo_enabled=1;s->map_player_methods_enabled=1;',
     's->player_max_ammo_enabled=1;s->player_viewmodel_enabled=1;s->map_player_methods_enabled=1;'),
    ('request->kind==GSC_PLAYER_GIVE_MAX_AMMO||request->kind==GSC_PLAYER_SHELLSHOCK||',
     'request->kind==GSC_PLAYER_SET_VIEWMODEL||request->kind==GSC_PLAYER_GIVE_MAX_AMMO||request->kind==GSC_PLAYER_SHELLSHOCK||'))
edit(v+'gsc_player_descriptor.inc',('||k==GSC_PLAYER_GIVE_MAX_AMMO))',
    '||k==GSC_PLAYER_GIVE_MAX_AMMO||k==GSC_PLAYER_SET_VIEWMODEL))'))
edit(h+'g_cod1_player_natives.inc',('    if(input->kind==GSC_PLAYER_SET_VIEWMODEL)return PlayerViewmodelInvoke(input,output,error,size,current,lease);',
    '''    if(input->kind==GSC_PLAYER_SET_VIEWMODEL){
        int route;
        if(PlayerNormalHealthBorrowed(input,sizeof(*input))||PlayerNormalHealthBorrowed(output,sizeof(*output))||
           PlayerNormalHealthBorrowed(error,size))return 0;
        route=GscMapPlayerSessionTake(input,output,current,lease,cod1EntityEpoch,level.time);
        if(route<0)return 0;
        if(route)return PlayerMapViewInvoke(input,output,error,size,current,lease);
        return PlayerViewmodelInvoke(input,output,error,size,current,lease);
    }'''))
edit(h+'g_cod1_player_viewmodel.inc',before_line('/* Player-owned state:',inc('player.inc')+'\n'))
reg=h+'g_cod1_actor_model_registry.inc'
edit(reg,before_line('static int ActorAcquireModelRegistration(',inc('resolve.inc')+'\n'),
   ('''    char text[MAX_STRING_CHARS];
    uint32_t index;
    int spawning, found = 0, slot, status, accepted = 0;''',
    '''    C1ActorModelScope owner;
    uint32_t index;
    int spawning, accepted = 0;'''),
   (block(reg,'    for ( index = 1; index < MAX_MODELS; ++index ) {','    memset( &entry, 0, sizeof( entry ) );'),
    '''    owner.lease=&lease;owner.spawning=spawning;owner.methodOwned=methodOwned;
    index=MapModelResolve(&request,ActorMapModelGate,&owner,&result.resource,result.nativeName);
    if(!index)goto done;
    result.modelIndex=index;
'''),
   ('strcpy( entry.name, text );','strcpy( entry.name, result.nativeName );'))
edit(g+'q_shared.h',('#define COD1_STATE_PROTOCOL 60 /* Shared player orientation in snapshots. */',
                     '#define COD1_STATE_PROTOCOL 61 /* Typed player view model slot on the snapshot wire. */'),
                    ('/* bg_cod1_viewhands.h port IDs, serialized in player state. */',
                     '/* Legacy view ID or tagged CS_MODELS slot, see bg_cod1_viewhands.h. */'))
revision_headers={}
for k in ('118C','453A'):
    path=f'tools/source-revisions/{k}/game/q_shared.h'
    assert (base/path).read_bytes()==(base/g/'q_shared.h').read_bytes()
    put(root/path,(root/g/'q_shared.h').read_bytes())
    revision_headers[path]=pin((root/path).read_bytes())
edit('src/qcommon/msg.c',('{ PSF( cod1ViewHands ), 2 },','{ PSF( cod1ViewHands ), 9 },'))
edit(g+'bg_cod1_viewhands.h',before_line('/* Port wire IDs,',inc('identity.inc')+'\n'),
    ('/* Port wire IDs, NOT retail model ordinals. Selected original _loadout models.',
     '/* Legacy wire IDs. Only the pre-existing non-map profile uses this adapter.'))
vp=g+'bg_cod1_viewprofile.h'
edit(vp,(block(vp,'static int CW_ViewLeafValid(','static int CW_ViewResourceParse('),
    'static int CW_ViewLeafValid(const char *text){return Cod1ViewLeafBytes(text,CW_VIEW_PATH);}\n'),
    ('''static int CW_ViewResourceName(char *out,size_t capacity,const char *prefix,const char *weapon,int handsId) {
    const char *hands=Cod1ViewHandsName(handsId);size_t n;
    if(!out||!prefix||!hands||!CW_ViewLeafValid(weapon))return 0;''',
     '''static int CW_ViewResourceKey(char *out,size_t capacity,const char *prefix,const char *weapon,const char*hands) {
    size_t n;
    if(!out||!prefix||!hands||(*hands&&!CW_ViewLeafValid(hands))||!CW_ViewLeafValid(weapon))return 0;'''),
    before_line('static const char *CW_ViewFallback(','''static int CW_ViewResourceName(char *out,size_t capacity,const char *prefix,const char *weapon,int handsId) {
    return CW_ViewResourceKey(out,capacity,prefix,weapon,Cod1ViewHandsName(handsId));
}
'''))
model=cg+'cg_cod1_viewmodel.h'
a='static qboolean CG_Cod1RegisterViewWeapon('
piece=block(model,'    if(strlen(def->name)+12>=sizeof(model))return qfalse;','    if(*CW_String(def,"adsOverlayShader"))')
common=piece.replace('CW_ViewResourceName(','CW_ViewResourceKey(').replace('def->name,selectedHands','def->name,hands')
common=sub(common,'&profile,sizeof(profile)','profile,sizeof(*profile)')
assert 'selectedHands' not in common
handle='''typedef struct {qhandle_t model;int nativeAnimated,nativeKind;} cgCod1ViewHandle;
static qboolean CG_Cod1ViewResource(const cwDef_t *def,const cwViewProfile *profile,cgCod1ViewHandle *v){
    const char *hands=profile->selectedHands?profile->hands:"";
    char model[MAX_QPATH];
    int i,requestedKind,nativeSetting=0;
    memset(v,0,sizeof(*v));
'''+common+'''    return qtrue;
}
static void CG_Cod1UseViewHandle(cgCod1ViewAssets *v,const cgCod1ViewHandle *next){
    v->model=next->model;v->nativeAnimated=next->nativeAnimated;v->nativeKind=next->nativeKind;
    v->nativeFallback=0;v->nativeFailed=0;
}
static qboolean CG_Cod1ViewReady(const cgCod1ViewAssets *v,int requested){
    return v->model&&(v->hands==requested||Cod1ViewMapSlot(requested)||
        (!requested&&Cod1ViewMapSlot(v->hands)));
}
'''
edit(model,('int nativeAnimated,nativeKind,nativeFailed,hands;',
    '''int nativeAnimated,nativeKind,nativeFailed,hands;
    char prefix[7];
    weaponInfo_t *port;'''),
    ('static int cg_cod1ActiveRoot=-1;',
    '''static int cg_cod1ActiveRoot=-1;
static unsigned cg_cod1ViewLevel;
static int cg_cod1ViewChanging;'''),
    ('void CG_Cod1ResetViewWeapons(void) {','void CG_Cod1ResetViewWeapons(void) {\n    ++cg_cod1ViewLevel;cg_cod1ViewChanging=0;'),
    ('cg_cod1ActiveRoot=root;cg_cod1ViewModel=v->model;','cg_cod1ActiveRoot=root;cg_cod1ViewModel=v->model;\n    cg_weapons[cg.predictedPlayerState.weapon].weaponModel[W_FP_MODEL]=v->model;'),
    (piece,'''    if(!CG_Cod1ViewResource(def,&profile,&selected))return qfalse;
    CG_Cod1UseViewHandle(v,&selected);
    v->port=weapon;
'''),
    before_line(a,handle+inc('client.inc')+'\n'),
    ('unsigned char header[9];char model[MAX_QPATH];\n    int requestedKind,nativeSetting=0,selectedHands=',
     'unsigned char header[9];cgCod1ViewHandle selected;\n    int selectedHands='),
    ('''    if(!Cod1ViewHandsName(selectedHands)){CG_Error("Invalid selected CoD hands ID");return qfalse;}
    if(v->model&&v->hands==selectedHands)return qtrue;''',
    '''    if(CG_Cod1ViewReady(v,selectedHands))return qtrue;
    /* Late registration starts with the definition. The next positive
     * snapshot will visit it even if the player value has not changed. */
    if(Cod1ViewMapSlot(selectedHands))selectedHands=0;
    if(!Cod1ViewHandsName(selectedHands)){CG_Error("Invalid selected CoD hands ID");return qfalse;}'''),
    ('(!cg_cod1Views[root].model||cg_cod1Views[root].hands!=ps->cod1ViewHands)',
     '!CG_Cod1ViewReady(&cg_cod1Views[root],ps->cod1ViewHands)'),
    ('            char fallback[MAX_QPATH];\n            if(!CW_ViewResourceName(fallback,sizeof(fallback),!Q_stricmp(definition->name,',
     '            char fallback[MAX_QPATH];\n            const char *hand=current->profile.selectedHands?current->profile.hands:"";\n            if(!CW_ViewResourceKey(fallback,sizeof(fallback),!Q_stricmp(definition->name,'),
    ('"cod1native/":"cod1view64/",definition->name,current->hands)', '"cod1native/":"cod1view64/",definition->name,hand)'),
    ('CW_ViewResourceName(fallback,sizeof(fallback),"cod1view64/",definition->name,current->hands)',
     'CW_ViewResourceKey(fallback,sizeof(fallback),"cod1view64/",definition->name,hand)'))
edit(cg+'cg_local.h',before_line('void CG_Cod1ResetViewWeapons(void);','qboolean CG_Cod1NextView(snapshot_t *,snapshot_t *);\n'))
edit(cg+'cg_snapshot.c',before_line('\t// check for extrapolation errors',
    '''\tif ( cgs.gametype == GT_SINGLE_PLAYER && !CG_Cod1NextView( snap, previous ) ) {
\t\tif ( cg.snap == previous && cg.nextSnap == snap )
\t\t\tCG_Error( "Invalid CoD view model or changed resource owner" );
\t\treturn qfalse;
\t}

'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1938 and len(changes)==12,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
