"""Attach the phase probe in the same accepted syscall interval as the scene receipt."""
from pathlib import Path
import shutil

def apply(directory):
    root=directory/"src/cgame"
    shutil.copyfile(Path(__file__).with_name("joint_probe.inc"),root/"measurement_joints.inc")
    def edit(file,pattern,replacement):
        p=root/file;s=p.read_bytes().decode('latin1');assert s.count(pattern)==1,(file,pattern,s.count(pattern))
        p.write_bytes(s.replace(pattern,replacement).encode('latin1'))
    a='cg_cod1_face_unmounted_actor.inc'
    edit(a,'#include "cg_cod1_source_pose.inc"', '#include "measurement_joints.inc"\n#include "cg_cod1_source_pose.inc"')
    before='if(!C1AB14_Accumulate(clip,phase,weight,sampled,clip->bones))return 0;'
    edit(a,before,before+'\n    if(COD1_IS_LADDER_FRAME(frame)){static const char *const names[]={"ladder_climbup","ladder_climboff","ladder_climbon","ladder_climbdown"};djLeaf(2,names[frame-COD1_FRAME_LADDER_UP],phase,weight);}')
    before='if(arm && returned)returned(ok);'
    edit(a,before,'if(ok)djAccept(r,&owner->visual,s->cod1TurretActorVersion);\n            '+before)
    f='cg_cod1_source_pose.inc';before='CGAP32_Decoded((unsigned)l->actor.number,decoded);'
    edit(f,before,before+'''
     if(djActive>=0){for(i=0;i<decoded->count;i++){
        const c1ast14Node_t *n=decoded->node+i;
        if(n->leaf>=0 && (unsigned)n->leaf<decoded->leaves)
            djLeaf(1,c1asp14Name[decoded->resource[n->leaf]],n->phase,n->currentWeight);
     }}''')
    f='cg_cod1_shared_client_frame.inc';before='if (!CGSP_Sample(lease,r,&owner->object,owner->rows,1,&owner->visual)) { ++cgspStats.clockRefused; return NULL; }'
    edit(f,before,'''if(djSlot(actor->number)){djActive=actor->number;memset(djChoice+djActive,0,sizeof(*djChoice));}
        '''+before.replace('++cgspStats.clockRefused','djActive=-1;++cgspStats.clockRefused')+'\n    djActive=-1;')
