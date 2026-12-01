"""Generate only a separate diagnostic renderer source tree from an official build's frozen src directory."""
from pathlib import Path
import re, shutil, sys
if len(sys.argv)!=3:raise SystemExit("emit.py <source src> <new destination>")
r=Path(__file__).resolve().parent
source,dest=(Path(x).resolve() for x in sys.argv[1:])
if dest.exists() or source in dest.parents:raise SystemExit("destination must be a fresh path outside source")
dest.mkdir(parents=True)
mode="diagnostic"
def replace(s,a,b,count=1):
    assert s.count(a)==count,(a,s.count(a),count)
    return s.replace(a,b)
def edit(name,fn):
    p=dest/'src'/name;s=p.read_text(encoding='utf8');p.write_text(fn(s),encoding='utf8')
def patch(s,anchor,v):return replace(s,anchor,v)
shutil.copytree(source,dest/'src',dirs_exist_ok=True)
render=dest/'src/renderer'; native='C1AA14_CaptureRegisteredLods' in (render/'tr_cod1_turret_actor_submission.inc').read_text()
edit('win32/win_glimp.c',lambda s:patch(s,'void GLimp_EndFrame( void ) {','extern void ActorTrace(int,int);\nvoid GLimp_EndFrame( void ) {'))
edit('win32/win_glimp.c',lambda s:patch(s,'        if ( !glConfig.smpActive ) {\n            CL_FrameTraceLeave(trace, FRAME_PHASE_SWAP);','        ActorTrace(1,0);\n        if ( !glConfig.smpActive ) {\n            CL_FrameTraceLeave(trace, FRAME_PHASE_SWAP);'))
files=['win32/win_glimp.c']
if mode=='diagnostic':
    shutil.copyfile(r/'lodqa_scene.inc',render/'lodqa_scene.inc')
    edit('renderer/tr_scene.c',lambda s:patch(s,'#include "tr_local.h"','#include "tr_local.h"\n#include "lodqa_scene.inc"'))
    edit('renderer/tr_scene.c',lambda s:patch(s,'R_Cod1ActorPreviewSubmit(fd);','fd=QA_Begin(fd);\n\tR_Cod1ActorPreviewSubmit(fd);'))
    edit('renderer/tr_scene.c',lambda s:patch(s,'R_RenderView( &parms );','R_RenderView( &parms );\n    QA_End();'))
    sub='renderer/tr_cod1_turret_actor_submission.inc'
    edit(sub,lambda s:replace(s,'int RE_AddCod1TurretActorToScene(const cod1TurretActorRenderState_t*input){','int RE_AddCod1TurretActorToScene(const cod1TurretActorRenderState_t*input){\n if(QA_Actor(input))return 1;'))
    edit(sub,lambda s:patch(s,'capture=C1AA14_CaptureRegistered','long long qaT=qaRow?QA_Now():0;\n capture=C1AA14_CaptureRegistered'))
    edit(sub,lambda s:patch(s,'if(!capture)return 0;','if(qaRow)qaRow->skin+=QA_Now()-qaT;\n if(!capture)return 0;qaT=qaRow?QA_Now():0;'))
    edit(sub,lambda s:patch(s,'memset(&entity,0,sizeof(entity));entity.e.reType=RT_MODEL;',
        'if(qaRow)qaRow->copy+=QA_Now()-qaT;\n memset(&entity,0,sizeof(entity));entity.e.reType=RT_MODEL;') if s.count('memset(&entity,0,sizeof(entity));entity.e.reType=RT_MODEL;')==1 else s.replace('memset(&entity,0,sizeof(entity));entity.e.reType=RT_MODEL;','if(qaRow)qaRow->copy+=QA_Now()-qaT;\n memset(&entity,0,sizeof(entity));entity.e.reType=RT_MODEL;',1))
    for target in ('renderer/tr_cod1_turret_actor_frontend.inc',):
        def front(s):
            s='extern int LODQA_On(void);extern long long LODQA_Time(void);extern void LODQA_Add(int,long long);\n'+s
            s=re.sub(r'void R_AddCod1TurretActorSurfaces\(trRefEntity_t\s*\*ent\)\s*\{','static void QA_RunActorSurfaces(trRefEntity_t*ent){',s,count=1)
            anchor=re.search(r'R_SetupEntityLighting\(&tr.refdef,\s*ent\);',s).group()
            s=replace(s,anchor,'{long long t=LODQA_On()?LODQA_Time():0;'+anchor+' if(t)LODQA_Add(3,LODQA_Time()-t);}')
            s=replace(s,re.search(r'if\s*\(\s*!tr.viewParms.isPortal\)\s*CL_FrameTraceActor\(snapshot->state.ownerNum\);',s).group(),
            'if(!tr.viewParms.isPortal){ if(LODQA_On()){LODQA_Add(7,1);LODQA_Add(8,snapshot->surfaces);for(i=0;i<snapshot->surfaces;i++){LODQA_Add(9,snapshot->geometry[i].numVerts);LODQA_Add(10,snapshot->geometry[i].numIndexes);}}CL_FrameTraceActor(snapshot->state.ownerNum);}')
            # Cache immutable mesh costs by sealed resource, part and selected level; receipt costs are outside skin timing.
            if native:
                s="extern int LODQA_Override(void);\n"+s
                s=replace(s,'bands, r_actorViewDist->value);','bands, LODQA_Override() ? (float)LODQA_Override() : r_actorViewDist->value);')
                block=(r/'lodqa_geometry.inc').read_text()
                marker='if ( !tr.viewParms.isPortal)' if 'if ( !tr.viewParms.isPortal)' in s else 'if(!tr.viewParms.isPortal){ if(LODQA_On())'
                assert marker in s
                s=s.replace(marker,'if(!tr.viewParms.isPortal && LODQA_On()) QA_CountGeometry(snapshot,tr.currentModel->cod1TurretActor);\n    '+marker)
                s=s.replace('static void QA_RunActorSurfaces(',block+'\nstatic void QA_RunActorSurfaces(')
            return s+'\nvoid R_AddCod1TurretActorSurfaces(trRefEntity_t *ent){long long t=LODQA_On()?LODQA_Time():0; QA_RunActorSurfaces(ent);if(t)LODQA_Add(1,LODQA_Time()-t);}\n'
        edit(target,front)
    files+=['renderer/tr_scene.c','renderer/tr_main.c']
