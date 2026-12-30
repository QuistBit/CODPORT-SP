"""Explicit adapter for the retained E30 resource and Eye ABI fixtures.

Real private read bodies are composed for the resource path. Its unselected
scripted numeric sampler remains a refusing leaf, as in E30; the real GAME
build and addressed replay cover the selected scripted production consumer.
"""
import hashlib
from pathlib import Path
import run_actor_eye_query_test as base
ROOT,HOST=base.ROOT,base.HOST

def install_unborrowed(directory, *, eye_query):
    """Provide the unselected phase used by the legacy, isolated callers."""
    source = (HOST / 'g_cod1_actor_pose_read.inc').read_text('utf-8')
    expected = 'if(!r||now!=level.time)return 0;\n if(!read)return r->tick==now;'
    if expected not in source:
        raise ValueError('review the current-pose branch of ActorPoseReadAllowed')
    # No borrowed frame can be issued in these fixtures. Enforce the
    # production current-time and record checks and refuse any other input.
    adapter = '''
static int ActorPoseReadAllowed(const C1GARecord *r,int now,const C1ActorPoseRead *read) {
    return !read&&r&&now==level.time&&r->tick==now;
}
'''
    if eye_query:
        adapter += '''
/* The isolated two-bone matrix provider has no alternate clock. */
static int ActorFaceClockSelected(unsigned i){(void)i;return 0;}
static int ActorPoseReadBegin(const GscEntityRef*r,int n,C1ActorPoseRead*out){(void)r;(void)n;(void)out;return 0;}
static int ActorFaceTagMatrixRead(const GscEntityRef*a,const char*n,int t,float out[16],int(*c)(void*),void*x,const C1ActorPoseRead*read){if(read)return 0;return G_Cod1ActorFaceTagMatrix(a,n,t,out,c,x);}
'''
    with (Path(directory) / 'actor_eye_layout.inc').open('a', encoding='utf-8') as out:
        out.write(adapter)


def adapt(directory,text,resources):
    d=Path(directory);changes=[];bodies=[]
    def body(file,signature):
        value=base.function((HOST/file).read_text(),signature)
        bodies.append({'source':str((HOST/file).relative_to(ROOT)),'signature':signature,'body':value})
        return value
    def edit(a,b):
        nonlocal text
        assert text.count(a)==1
        text=text.replace(a,b);changes.append([a,b])
    if resources:
        p=d/'eye_face_frame.inc'
        p.write_text(p.read_text()+'''\nstatic cod1ActorReadPhase_t c1TestReadPhase;
static int c1TestReadLive;
int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*out){if(!out||!c1TestReadLive)return 0;*out=c1TestReadPhase;return 1;}
'''+ '#include "'+str(HOST/'g_cod1_actor_pose_read.inc').replace('\\','/')+'"\n')
        p=d/'eye_face_sample.inc';p.write_text(body('g_cod1_actor_face_host.inc','static int ActorFaceUnmountedSampleRead(')+'\n'+p.read_text())
        p=d/'eye_face_face_functions.inc';s=p.read_text();anchor='int G_Cod1ActorFaceTagMatrix('
        assert s.count(anchor)==1;s=s.replace(anchor,body('g_cod1_actor_face_tags.inc','static int ActorFaceTagMatrixRead(')+'\n'+anchor);p.write_text(s)
        edit('#define G_Cod1ActorFaceTagMatrix EFProductionFaceMatrix',
             '''static int ActorScriptedSampleFullRead(const GscEntityRef*r,int n,float a[98],float p[2][21],float f[2][25],int(*c)(void*),void*x,const C1ActorPoseRead*read){(void)r;(void)n;(void)a;(void)p;(void)f;(void)c;(void)x;(void)read;CHECK(0);return 0;}
#define ActorFaceTagMatrixRead EFProductionFaceRead
#define G_Cod1ActorFaceTagMatrix EFProductionFaceMatrix''')
        edit('#undef G_Cod1ActorFaceTagMatrix', '''#undef G_Cod1ActorFaceTagMatrix
#undef ActorFaceTagMatrixRead
static int ActorFaceTagMatrixRead(const GscEntityRef*a,const char*n,int t,float out[16],int(*c)(void*),void*x,const C1ActorPoseRead*read){int ok;++efFacts.faceCalls;EFCOUNT(face,1);ok=EFProductionFaceRead(a,n,t,out,c,x,read);if(ok){memcpy(efMatrix,out,64);efMatrixValid=1;}return ok;}''')
        edit('case 6:++cod1EntityGeneration[efRequest.receiver.slot];break;',
             'case 6:++cod1EntityGeneration[efRequest.receiver.slot];break;case 7:++c1TestReadPhase.generation;break;case 8:c1TestReadLive=0;break;')
    else:
        install_unborrowed(d, eye_query=True)
    reverse=text
    for a,b in reversed(changes):reverse=reverse.replace(b,a,1)
    return text,{'fixture_edits':changes,'exact_reverse':True,'reverse_sha256':hashlib.sha256(reverse.encode()).hexdigest(),'actual_bodies':bodies,'pose_owner_source':str(HOST/'g_cod1_actor_pose_read.inc') if resources else None,'scope':'Authored phase receipt and unselected scripted sampler; real read owner/private Face sampler and matrix. No GAME Session execution.'}
