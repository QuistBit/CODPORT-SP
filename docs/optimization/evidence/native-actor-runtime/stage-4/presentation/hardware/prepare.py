"""Apply the private renderer-evidence probes to inputs copied from the selected build."""
from pathlib import Path
import argparse
import shutil

HERE=Path(__file__).resolve().parent
CG='src/cgame/cg_cod1_face_unmounted_actor.inc'
MODEL='src/renderer/tr_cod1_turret_actor.h'
SUBMIT='src/renderer/tr_cod1_turret_actor_submission.inc'
FRONT='src/renderer/tr_cod1_turret_actor_frontend.inc'


def replace(s,before,after):
    if s.count(before)!=1:raise ValueError('missing unique source anchor: '+before[:80])
    return s.replace(before,after)


def patch(root,kind):
    file={'cg':CG,'model':MODEL,'submit':SUBMIT,'front':FRONT}[kind]
    path=root/file
    src=path.read_bytes().decode('latin1').replace('\r\n','\n')
    if kind=='cg':
        include=root/'src/cgame/cg_ents.c'
        text=include.read_bytes().decode('latin1')
        text=replace(text,'#include "cg_local.h"','#include "cg_local.h"\n#define WIN32_LEAN_AND_MEAN\n#define NOMINMAX\n#include <windows.h>')
        include.write_bytes(text.encode('latin1'))
        before='ok=trap_R_AddCod1TurretActorToScene(&owner->visual)==1;'
        control='''
            typedef void (__cdecl *Arm)(const void*,unsigned,int,int,unsigned,int,int,int,int,const float*,const float*,const float*,const float*);
            typedef void (__cdecl *Result)(int);
            static Arm arm;static Result returned;static int looked;
            const cod1TurretActorRenderState_t *p=&owner->visual;
            if(!looked){HMODULE host=GetModuleHandleA(NULL);looked=1;
                arm=(Arm)GetProcAddress(host,"C1PresentArm");returned=(Result)GetProcAddress(host,"C1PresentReturn");}
            if(arm && returned)arm(p,sizeof(*p),s->cod1TurretActorVersion,p->ownerNum,p->generation,p->sampleTick,
                               p->hModel,p->boneCount,cg.time,p->origin,p->baseAngles,p->p[0],p->q[0]);
            '''+before+'''
            if(arm && returned)returned(ok);'''
        src=replace(src,before,control)
    elif kind=='model':
        src=replace(src,' shader_t **shader;',' shader_t **shader;\n unsigned diagnosticId,diagnosticWire; int diagnosticTime;')
    elif kind=='submit':
        decl='extern unsigned C1PresentQueued(const void*,const void*,unsigned,const void*,unsigned*,int*);\n'
        end='frame->entities[r_numentities++]=entity;return 1;'
        src=decl+replace(src,end,'''snapshot=entity.cod1TurretActorSubmission;
 snapshot->diagnosticId=C1PresentQueued(input,&snapshot->state,sizeof(snapshot->state),snapshot,&snapshot->diagnosticWire,&snapshot->diagnosticTime);
 '''+end)
    else:
        decl='extern void C1PresentSurfaces(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned,unsigned,const void*,const void*,unsigned,int,int,const float*,const float*,const float*,const float*);\n'
        old='*snapshot=*captured.cod1TurretActorSubmission;snapshot->nextPending=next;'
        src=replace(src,old,'''unsigned id=snapshot->diagnosticId,wire=snapshot->diagnosticWire;int time=snapshot->diagnosticTime;
   '''+old+'''
   snapshot->diagnosticId=id;snapshot->diagnosticWire=wire;snapshot->diagnosticTime=time;''')
        loop='for(i=0;i<snapshot->surfaces;i++)R_AddDrawSurf((surfaceType_t*)(snapshot->geometry+i),snapshot->shader[i],0,qfalse,qfalse);'
        src=decl+replace(src,loop,'''{int before=tr.refdef.numDrawSurfs,observed=0;
 '''+loop+'''
 if(snapshot->diagnosticId && tr.refdef.numDrawSurfs-before==(int)snapshot->surfaces){
    for(i=0;i<snapshot->surfaces;++i)if(tr.refdef.drawSurfs[(before+i)&DRAWSURF_MASK].surface==(surfaceType_t*)(snapshot->geometry+i))++observed;
 }
 if(snapshot->diagnosticId){const cod1TurretActorRenderState_t *p=&snapshot->state;
 C1PresentSurfaces(snapshot->diagnosticId,snapshot->diagnosticWire,p->ownerNum,p->generation,p->sampleTick,p->hModel,p->boneCount,
  snapshot,p,sizeof(*p),snapshot->diagnosticTime,observed==(int)snapshot->surfaces?observed:-1,p->origin,p->baseAngles,p->p[0],p->q[0]);}
 }''')
    path.write_bytes(src.encode('latin1'))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('private_source',type=Path)
    opt=parser.parse_args()
    for group in ('cg','model','submit','front'):patch(opt.private_source,group)
