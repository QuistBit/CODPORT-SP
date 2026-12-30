"""Build only text fragments. Run after X86/prepare_test.py on a new output."""
import hashlib
from pathlib import Path
import subprocess
import sys
if not __debug__:
    raise RuntimeError('Assertions required')
out=Path(sys.argv[1]).resolve()
assert out.is_relative_to((Path.cwd()/'build/worker').resolve())
base='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
face=subprocess.check_output(['git','show',base+':src/game/gsc_host/g_cod1_actor_face_frame.inc']).decode()
def function(name):
    i=face.index(' '+name+'(')
    j=face.rindex('\n',0,i)+1
    assert face[j:i].startswith('static ')
    return face[j:face.index('\n}',i)+2]
def emit(name,data):
    p=out/name
    assert not p.exists()
    p.write_bytes(data.encode())
    print(name,hashlib.sha256(p.read_bytes()).hexdigest())
def replace(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
emit('fence.inc','\n'.join(function('ActorFaceFrame'+n) for n in ('Fence','ReadCurrent','Publish','Commit'))+'\n')
emit('controls.inc',Path(__file__).with_name('controls.inc').read_text('utf-8-sig'))
probe=out/'probe.c'
assert hashlib.sha256(probe.read_bytes()).hexdigest()=='977da46d6819ac1d9b335849bd30364fb97d3dcd1fe8cf3b4fa31fb9f19489f0'
assert hashlib.sha256((out/'candidate.inc').read_bytes()).hexdigest()=='a152ace66be72084787f201447dfbcb4d5b9320855b655433c8bc440223efa83'
p=probe.read_text('utf8')
p=replace(p,'static size_t allocs,bytes,frees;','static size_t allocs,bytes,frees,treeAttempts,failTree;')
p=replace(p,'trackMalloc(size_t n){','trackMalloc(size_t n){if(n==66496&&++treeAttempts==failTree)return NULL;')
p=replace(p,'struct {c1asb14Bank_t bank;} cod1ScriptedResources;', 'struct {c1asb14Bank_t bank;uint64_t revision;} cod1ScriptedResources;')
p=p[:p.index('static uint64_t stamp(')] + '''#include "controls.inc"
int main(void){
 const unsigned clips[]={899,900,887,888,889};unsigned i;
 CHECK(sizeof(nodes[0])==66496);
 init();controls();
 for(i=0;i<5;i++){compare(clips[i],0);compare(clips[i],1);}
 additional();
 C1ASB14_Free(&cod1ScriptedResources.bank);
 return 0;
}
'''
assert 'bench(' not in p and 'QueryPerformance' not in p
probe.rename(out/'probe.x86.txt')
emit('probe.c',p)
