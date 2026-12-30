from pathlib import Path
w=Path('build/native-game-runtime/iteration-0652')
def read(name):return (w/name).read_text('utf-8-sig')
def put(name,data):
    if __name__!='verify' and not (w/name).is_file():(w/name).write_bytes(data.encode())
    assert (w/name).read_bytes()==data.encode()
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
s=read('probe.c')
s=sub(s,'#include "gsc_host/g_cod1_entity_host.c"','#include "pose-src/src/game/gsc_host/g_cod1_entity_host.c"')
s=sub(s,'assert((ordinal?matched==1:bank.count>0)&&count>1&&!node[0].ordinal);',
      '''assert(!ordinal&&!matched&&!bank.count&&count==2&&t->live==2&&
        node[0].ordinal==0&&node[1].ordinal==4&&node[0].currentWeight==1&&node[1].currentWeight==1);
 assert(m->full->assembly->count==1&&bank.bones==73&&bone==32);''')
s=sub(s,'assert(C1AST14_Sample(&bank,node,count,accum,128)&&ActorPronePosePacket(cod1Actors,level.time,controller));',
      '''memset(accum,0,sizeof(accum));
 assert(ActorPronePosePacket(cod1Actors,level.time,controller));''')
s=sub(s,'C1AD14_Build(m->full,accum,bank.bones,&pose)','C1AW14_Build(m->full->raw[0],accum,bank.bones,&pose)')
s=sub(s,'assert(C1AW584_TagMatrix(&pose,e->r.currentOrigin,e->r.currentAngles,bone,matrix));',
      '''c1aw14Pose_t placed;
 assert(C1AW14_Place(&pose,e->r.currentOrigin,e->r.currentAngles,&placed));
 memcpy(matrix,placed.matrix[bone],sizeof(matrix));''')
put('pose.c',s)
f=sub(read('vfs.py'),"kind in ('draft','plain','asan','stock')","kind in ('sample','safe')")
put('pose-vfs.py',f)
a=read('probe.cmd')
a=sub(a,'if "%~1"=="asan"','if "%~1"=="safe"')
a=sub(a,'if "%K%"=="asan" set "A=/O1 /fp:precise /Zi /fsanitize=address /Fdasan\\test.pdb"',
      'if "%K%"=="safe" set "A=/O1 /fp:precise /Zi /fsanitize=address /Fdsafe\\test.pdb"')
a=a[:a.index('if "%K%"=="draft"')]+'''set "N=plain\\map.obj pose.c plain\\life.obj"
if "%K%"=="safe" set "N=map.c pose.c life.c"
if "%~3"=="run" goto verify
'''+a[a.index('cl %F%'):]
a=sub(a,'python -B vfs.py','python -B pose-vfs.py')
put('pose.cmd',a)
