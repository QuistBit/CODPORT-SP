"""Add private 0/1 selection and actual mode counts to the existing fixed-view observer."""
import argparse
from pathlib import Path

def replace(s,old,new):
    assert s.count(old)==1,(old,s.count(old))
    return s.replace(old,new)

def adapt(source):
    s=replace(source,"shutil.copytree(source,dest/'src',dirs_exist_ok=True)", """shutil.copytree(source,dest/'src',dirs_exist_ok=True)
import os
overlay=Path(os.environ['CODPORT_COMPACT_OVERLAY'])/'src/renderer'
for path in overlay.iterdir():
    if path.is_file():shutil.copy2(path,dest/'src/renderer'/path.name)""")
    key="shutil.copyfile(r/'lodqa_scene.inc',render/'lodqa_scene.inc')"
    s=replace(s,key,key+'''
    scene=(render/'lodqa_scene.inc').read_text()
    scene=replace(scene,'static cvar_t *qaCapture,','static cvar_t *qaCompact;\\nstatic cvar_t *qaCapture,')
    scene=replace(scene,'qaCapture=ri.Cvar_Get','qaCompact=ri.Cvar_Get("r_privateActorCompact","0",0);qaCapture=ri.Cvar_Get')
    scene=replace(scene,'int count, admitted, submitted,','int count, admitted, submitted, compactActors,')
    scene=replace(scene,'lod2,lod3\\\\n','lod2,lod3,compactActors\\\\n')
    scene=replace(scene,'%d\\\\n",freq.QuadPart','%d,%d\\\\n",freq.QuadPart')
    scene=replace(scene,'r->levelParts[3]);','r->levelParts[3],r->compactActors);')
    scene=replace(scene,'case 7:qaRow->submitted++','case 16:qaRow->compactActors+=(int)value;break;case 7:qaRow->submitted++')
    (render/'lodqa_scene.inc').write_text(scene)
''')
    old="""edit(sub,lambda s:patch(s,'capture=C1AA14_CaptureRegistered','long long qaT=qaRow?QA_Now():0;\\n capture=C1AA14_CaptureRegistered'))"""
    new="""edit(sub,lambda s:patch(s,'compact=model->cod1TurretActor->sealed.storage!=NULL;',
        'long long qaT=qaRow?QA_Now():0;\\n compact=qaCompact && qaCompact->integer && model->cod1TurretActor->sealed.storage!=NULL;'))"""
    s=replace(s,old,new)
    s=replace(s,"LODQA_Add(7,1);LODQA_Add(8,","LODQA_Add(7,1);LODQA_Add(16,snapshot->compact!=NULL);LODQA_Add(8,")
    for field in ["numVerts","numIndexes"]:
        key="snapshot->geometry[i]."+field
        s=replace(s,key,"(snapshot->compact?snapshot->compact[i]."+field+":"+key+")")
    s=replace(s,"files+=['renderer/tr_scene.c','renderer/tr_main.c']","files+=['renderer/tr_scene.c','renderer/tr_main.c','renderer/tr_model.c','renderer/tr_surface.c']")
    return s

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("emitter",type=Path)
    ap.add_argument("output",type=Path)
    a=ap.parse_args()
    a.output.write_text(adapt(a.emitter.read_text()))
