from pathlib import Path
import sys,hashlib,json,subprocess
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve()/'src'
mode=sys.argv[2]
work=Path('build/worker/x44').resolve()
out=work/sys.argv[3]
assert mode in ('probe','verify') and out.resolve().parent==work
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def get(n):return (src/n).read_text('latin1')
def section(n,sig):
 s=get(n)
 assert s.count(sig)==1
 i=s.index(sig)
 return s[i:s.index('\n}',i)+2]+'\n'
def lines(n,lo,hi):return '\n'.join(get(n).splitlines()[lo-1:hi])+'\n'
msg='qcommon/msg.c'
face='cgame/cg_cod1_face_unmounted_actor.inc'
shared='cgame/cg_cod1_shared_pose.inc'
payload='qcommon/cod1_actor_source_pose_payload14.h'
wire='game/source_pose_wire.h'
assert 'cod1TurretActorCurrent[1][21] ), 0}' in lines(msg,1123,1123)
assert 'fullFloat == 0.0f' in lines(msg,1419,1419)
assert '*(float *)toF = 0.0f;' in lines(msg,1570,1570)
assert 'memcpy(payload+140,s->cod1TurretActorCurrent,50*4)' in get(wire)
assert 'memcpy(v+181,p->controller,24)' in get(payload)
assert 'memcpy(p.controller,input+181,24)' in get(payload)
assert 'root.t[2]=v[5]' in get('qcommon/cod1_actor_prone_pose_apply14.h')
assert 'CG_BlendActorPose(&state,&second->pose,cg.frameInterpolation)' in get(face)
assert 'CGFA4_SamplePose(&local,resource,NULL,&source,o->controller,pose)' in get(shared)
assert 'o->controller' in get(shared)
s=lines(msg,1272,1273)+'''
static float delta(float input){
 Tape tape={0},*msg=&tape;int to=0,*toF=&to,oldsize=0,trunc=0,print=0;float fullFloat=0,value;
 memcpy(toF,&input,4);
'''+lines(msg,1416,1440)+'\n to=0;\n'+lines(msg,1569,1588)+'''
 CHECK(tape.at==tape.n);
 memcpy(&value,toF,4);return value;
}
'''
s+=section('game/q_math.c','float LerpAngle( float from, float to, float frac ) {')
s+=section(face,'static void CG_BlendActorPose(')
s+=section(shared,'static int CGSP_CompareBones(const cod1TurretActorRenderState_t *a,')
if mode=='probe':
 out.mkdir()
 (out/'sliced.inc').write_bytes(s.encode('latin1'))
 (out/'unit.c').write_bytes((here/'unit.c').read_bytes())
 cmd=r'''@echo off
call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars32.bat" >nul || exit /b 1
cl /nologo /std:c11 /MP1 /Od /MT /Gy /Gw /fp:precise /D_CRT_SECURE_NO_WARNINGS /I"'''+str(src)+r'''" /sourceDependencies deps.json unit.c /Fe:unit.exe /link /OPT:REF /STACK:8388608
exit /b %errorlevel%
'''
 (out/'one.cmd').write_text(cmd)
 for label,cmd in [('build',['cmd.exe','/d','/c','one.cmd']),('run',[str(out/'unit.exe')])]:
  r=subprocess.run(cmd,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  (out/(label+'.log')).write_bytes(r.stdout)
  (out/(label+'.rc')).write_text(str(r.returncode))
  print(r.stdout[:1200].decode(errors='replace'))
  if r.returncode:raise SystemExit(r.returncode)
assert (out/'sliced.inc').read_bytes()==s.encode('latin1')
assert (out/'unit.c').read_bytes()==(here/'unit.c').read_bytes()
assert (out/'build.rc').read_text()==(out/'run.rc').read_text()=='0'
assert b'PASS v29 word=186' in (out/'run.log').read_bytes()
files={msg,face,shared,payload,wire,'game/q_math.c','cgame/cg_cod1_source_pose.inc','cgame/cg_cod1_shared_presentation.inc','game/gsc_host/g_cod1_actor_source_pose.inc','game/gsc_host/g_cod1_shared_dobj.inc'}
for path in json.loads((out/'deps.json').read_text('utf-8-sig'))['Data']['Includes']:
 p=Path(path).resolve()
 if p.is_relative_to(src):files.add(p.relative_to(src).as_posix())
r=dict(inputs={n:sha(src/n) for n in sorted(files)},unit=sha(here/'unit.c'),outputs={n:sha(out/n) for n in ('sliced.inc','build.rc','run.rc','build.log','run.log')})
f=here/'receipt.json'
if mode=='probe':f.write_bytes((json.dumps(r,indent=2)+'\n').encode())
else:assert json.loads(f.read_text('utf-8-sig'))==r
print('verified',len(files),'source files')
