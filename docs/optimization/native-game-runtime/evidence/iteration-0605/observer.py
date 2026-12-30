from pathlib import Path
import ast,hashlib,shutil,os,types,sys,json
from types import SimpleNamespace
d=Path('docs/optimization/native-game-runtime/evidence')
b=d/'iteration-0101/build_proposal_game.py'
route=d/'iteration-0328/build_route_cgame.py'
ui=d/'iteration-0335/build_pregame_ui.py'
voice=d/'iteration-0335/build_range_cgame.py'
inc=d/'iteration-0335/cg_e0330_route.inc'
pins={b:'ded01c9cc1ce81e7eb390cf406ef8dfd497b3a711e32bd793441ae3b37f9919c',
      route:'4e5c1973f00cbfc1f3f77f85bf34f2f218cd9a73d223fd4318cb2c3d6394af21',
      ui:'95c5d004b94b585bf3c913d20b76314abc6c5f9edbf920ee0ac161abe5b06a9a',
      voice:'09cab9388b52ab1d1626248c8da2f16eee393aaf5d482d35f02ac06fe0a8c589',
      inc:'06a0159de0af6e32c8bf1928237833ef6a7c78d3701e23192a68435599f275d2'}
for p,t in pins.items():assert hashlib.sha256(p.read_bytes()).hexdigest()==t,p
def single(t,x,y):
    assert t.count(x)==1,x
    return t.replace(x,y)
def old_function(p,n,**deps):
    tree=ast.parse(p.read_text(encoding="utf-8-sig"))
    func,=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name==n]
    env={'Path':Path,**deps}
    exec(compile(ast.Module(body=[func],type_ignores=[]),str(p),'exec'),env)
    return env[n]
def unchanged(source,dest,**kwargs):return dest
def apply(root):
    old_function(route,'copy_inputs',copytree=unchanged,WORK=inc.parent)(None,root)
    old_function(ui,'copy_inputs',original_copy=unchanged)(None,root)
    old_function(voice,'observed_copy',copy_inputs=unchanged)(None,root)
    path=root/'cgame/cg_e0330_route.inc'
    body=path.read_text(encoding="utf-8")
    body=single(body,'char enabled[8], data[8]','char enabled[MAX_QPATH+1], data[8]')
    body=single(body,'!strcmp(enabled, "1")','enabled[0] && cgs.mapname[0] && !strcmp(enabled, cgs.mapname)')
    path.write_text(body,encoding='utf-8',newline='\n')
    draw=root/'cgame/cg_draw.c'
    before=draw.read_text(encoding="utf-8-sig")
    witness=r'''/* Local test observer only. No inputs or simulated controller state.
 * Called after the real world and HUD draw routines. No frame readback. */
#include "../game/bg_cod1_script_entity.h"
static void CG_E0595Scene(void){
    static int last=-1,previousCount=-1,lastObject=-1;
    static unsigned samples;
    const char *raw,*p;
    const entityState_t *body=NULL;
    int i,stamp,current,vehicles=0,flight=0,id=-1;
    vec3_t pos={0,0,0};
    int fog=-1;
    if(!cg.snap||samples>=384 || cg.demoPlayback || cg_norender.integer ||
        (cg.snap->snapFlags&SNAPFLAG_NOT_ACTIVE) || !cgs.mapname[0] ||
        Q_stricmp(cgs.mapname,"maps/pathfinder.bsp"))return;
    stamp=cg.snap->serverTime;
    if(stamp<0 || stamp==last)return;
    raw=CG_ConfigString(CS_COD1_OBJECTIVES);
    p=strstr(raw,"\\state\\");
    current=(p && p[7]>='0' && p[7]<='5' && (p[8]=='\\'||p[8]==0))?p[7]-'0':-1;
    for(i=0;i<cg.snap->numEntities;i++){
        const entityState_t *e=&cg.snap->entities[i];
        if(e->eType!=ET_GENERAL || e->density!=COD1_VEHICLE_NET_MARKER)continue;
        ++vehicles;
        if(e->modelindex>0 && e->modelindex<MAX_MODELS &&
           !Q_stricmp(CG_ConfigString(CS_MODELS+e->modelindex),"xmodel/c47")){
            if(!flight)body=e;
            ++flight;
        }
    }
    if(last>=0 && samples>=16 && stamp>last && stamp-last<250 && previousCount==flight && lastObject==current)return;
    if(body){id=body->number;VectorCopy(body->pos.trBase,pos);}
#if defined(COD1_DIRECT_FOG_WIP) && COD1_DIRECT_FOG_WIP
    fog=CG_Cod1DirectFogActive();
#endif
    last=stamp;previousCount=flight;lastObject=current;++samples;
    CG_Printf("[E0595 SCENE] n=%u snap=%d time=%d cmd=%d frame=%d ui=%d fog=%d state=%d key=%d org=%d vehicles=%d flight=%d slot=%d pos=%.3f,%.3f,%.3f player=%.3f,%.3f,%.3f link=%d ground=%d pm=%d ignore=%d\n",
       samples,stamp,cg.time,cg.snap->ps.commandTime,cg.clientFrame,(trap_Key_GetCatcher()&KEYCATCH_UI)!=0,
       fog,current,strstr(raw,"PATHFINDER_OBJ0")!=NULL,strstr(raw,"\\org\\")!=NULL,
       vehicles,flight,id,pos[0],pos[1],pos[2],
       cg.snap->ps.origin[0],cg.snap->ps.origin[1],cg.snap->ps.origin[2],cg.snap->ps.cod1LinkMode,
       cg.snap->ps.groundEntityNum,cg.snap->ps.pm_type,(cg.snap->ps.pm_flags&PMF_IGNORE_INPUT)!=0);
}'''
    first='void CG_DrawActive( stereoFrame_t stereoView ) {'
    after=single(before,first,witness+'\n\n'+first)
    last='    CG_R241TraceHudEnd();'
    after=single(after,last,last+'\n    CG_E0595Scene();')
    assert after.index('trap_R_RenderScene( &cg.refdef );',after.index(first))<after.index('    CG_E0595Scene();')
    draw.write_text(after,encoding='utf-8',newline='\n')
    loop=root/'cgame/cg_cod1_loop_sound.inc'
    t=loop.read_text(encoding="utf-8-sig")
    previous='''  if(C1P_Encode(wire,sizeof(wire),p))trap_SendClientCommand(wire);
  if(!CGL_Current(e,inc,rev))goto abort;'''
    extra=r'''
  /* Post-frame test witness. No synthetic receipt, no extra command. */
  if(p->live && ((row->next.native_parameters==C1L_SAMPLE && C1P_Matches(p,&row->next)) ||
     (row->accepted.native_parameters==C1L_SAMPLE && C1P_Matches(p,&row->accepted)))){
   CG_Printf("[E0606 SAMPLE] time=%d owner=%u gen=%u state=%u active=%d audible=%d\n",
      cg.time,p->entity,p->generation,p->status,row->active,row->audible);
   if(!CGL_Current(e,inc,rev))goto abort;
  }'''
    t=single(t,previous,previous+extra+r'''
  if(!p->live && row->accepted.native_parameters==C1L_SAMPLE &&
     CGL_SameOwner(&row->accepted,&row->next) && C1P_Matches(p,&row->next)){
   CG_Printf("[E0607 RETIRE] time=%d owner=%u gen=%u state=%u active=%d audible=%d\n",
      cg.time,p->entity,p->generation,p->status,row->active,row->audible);
   if(!CGL_Current(e,inc,rev))goto abort;
  }''')
    stop='''    r.operation=C1L_STOP;r.packet=row.accepted;ok=trap_Cod1LoopStream(&r);
    if(!CGL_Current(e,inc,rev))goto abort;'''
    t=single(t,stop,stop+r'''
    if(row.accepted.native_parameters==C1L_SAMPLE){
     CG_Printf("[E0607 STOP] time=%d owner=%u gen=%u ok=%d active=%d audible=%d newer=%d\n",
        cg.time,row.next.sound.entity,row.next.generation,ok,row.active,row.audible,
        row.next.sound.sequence>row.accepted.sound.sequence);
     if(!CGL_Current(e,inc,rev))goto abort;
    }''')
    loop.write_text(t,encoding='utf-8',newline='\n')
    ambient=root/'cgame/cg_cod1_ambient.inc'
    t=ambient.read_text(encoding="utf-8-sig")
    dispatch=r'''    if(trap_Cod1ScriptAmbient(&play)!=1 && CCA_Current(&lease))
        CG_Printf("CoD1 ambience: sound engine refused opening track\n");'''
    observed=r'''    {
        int result=trap_Cod1ScriptAmbient(&play);
        if(result!=1 && CCA_Current(&lease))
            CG_Printf("CoD1 ambience: sound engine refused opening track\n");
        if(CCA_Current(&lease))
            CG_Printf("[E0607 AMBIENT] time=%d accepted=%d loop=%d gain=%.3f fade=%d alias=%s\n",
                cg.time,result,play.plan.looping,play.plan.gain,play.transitionMs,play.alias);
    }'''
    ambient.write_text(single(t,dispatch,observed),encoding='utf-8',newline='\n')
    return root
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
root=Path(os.environ['CODPORT_PROPOSAL_ROOT']).resolve()
owner=Path(__file__).parent.resolve()
assert owner==root.parent and owner.name=='iteration-0605'
assert root.name=='candidate-src' and root.parent.parent.resolve()==Path('build/native-game-runtime').resolve()
inputs_pin=json.loads((root.parent/'BUILD_INPUTS.json').read_bytes())
original=scan(root)
assert aggregate(original)==inputs_pin['source']['after']
def overlay(subdir):
    assert subdir.resolve()==(owner/'observer/obj/inputs/src').resolve()
    apply(subdir)
    staged=scan(subdir.parent)
    changes={k:v for k,v in staged.items() if original.get(k)!=v}
    assert set(changes)=={'src/cgame/cg_e0330_route.inc','src/cgame/cg_draw.c','src/cgame/cg_view.c','src/cgame/cg_cod1_voice.inc','src/ui/ui_main.c','src/cgame/cg_cod1_loop_sound.inc','src/cgame/cg_cod1_ambient.inc'},set(changes)
    assert len(staged)==len(original)+1 and set(original)<=set(staged)
    with (owner/'observer/overlay.json').open('xb') as f:
        f.write((json.dumps(dict(before=aggregate(original),after=aggregate(staged),changes=changes),indent=2,sort_keys=True)+'\n').encode())
src=single(b.read_text(encoding="utf-8"),'if name not in ("game",): continue','if name not in ("cgame", "ui"): continue')
mark='shutil.copytree(ROOT / "src", inputs / "src", ignore=shutil.ignore_patterns(".vs"))'
src=single(src,mark,mark+'\n    overlay(inputs / "src")')
assert sys.argv[1:]==[] and not (owner/'observer').exists()
sys.argv=[str(b),'--output',str(owner/'observer')]
exec(compile(src,str(b),'exec'),{'__file__':str(b),'__name__':'__main__','overlay':overlay})
assert scan(root)==original
