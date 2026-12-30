"""Compile only the paired constructor, import and note fixture (MSVC x86)."""
import hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path
if not __debug__:raise RuntimeError('checks required')
lab, out = (Path(s).resolve() for s in sys.argv[1:])
assert out.parent==lab.parent and out.name.startswith('joint')
assert not any((out/f).exists() for f in ('compile.log','deps.json','probe.exe','probe.obj','compiler.json'))
base=lab/'build/worker/x87'
g=base/'src/game'
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def seal(p):return pin(p.read_bytes())
def write(name,data):
    with (out/name).open('xb') as f:f.write((json.dumps(data,indent=2,sort_keys=True)+'\n').encode())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def toolchain():
    cl=Path(shutil.which('cl.exe'))
    binaries=[cl,Path(shutil.which('link.exe')),cl.parent/'c1.dll',cl.parent/'c2.dll',cl.parent/'mspdbcore.dll']
    libpaths=[Path(p)for p in os.environ['LIB'].split(';') if p]
    libs=['winmm.lib','libcmt.lib','libvcruntime.lib','libucrt.lib','kernel32.lib','oldnames.lib']
    for lib in libs:binaries.append(next(p/lib for p in libpaths if (p/lib).is_file()))
    tc=dict(vctools=os.environ['VCToolsVersion'],sdk=os.environ['WindowsSDKVersion'].strip('\\'),files={f.name:seal(f)for f in binaries})
    md={}
    for name in ('msvcrt.lib','vcruntime.lib','ucrt.lib'):
        md[name]=seal(next(p/name for p in libpaths if (p/name).is_file()))
    return tc,md
inputs=read(out/'prepared.json')
project=read(lab/'PROJECTION.json')
for k,h in inputs.items():assert seal(out/k)==h,k
for k,h in project['inputs'].items():assert seal(lab/k)==h,k
tc,md=toolchain()
prev=read(Path('docs/optimization/native-game-runtime/evidence/iteration-0667/BUILD_INPUTS.json'))
assert aggregate(tc)==prev['toolchain']
assert os.environ['VSCMD_ARG_TGT_ARCH']=='x86'
args=['/nologo','/Gy','/W3','/MP1','/std:c11','/fp:precise','/DWIN32','/DCHECK_COMMIT','/D_CRT_SECURE_NO_WARNINGS']
dirs=[g,g.parent/'server',g.parent/'qcommon',g/'cod1_gsc',g/'gsc_host',base/'stand']
suffix=['/O2','/MD','/sourceDependencies','deps.json','/Feprobe.exe','probe.c','/link','/OPT:REF','/STACK:8388608','/INCREMENTAL:NO']
cmd=args+['/I'+str(p) for p in dirs]+suffix
profile=args+['/I'+p.relative_to(lab).as_posix() for p in dirs]+suffix
write('compiler.json',dict(cpu='x86',toolchain=tc,dynamic_libs=md,profile=profile,raw_command=aggregate(cmd),
                           projected=seal(lab/'PROJECTION.json'),inputs=inputs))
res=subprocess.run(['cl.exe',*cmd],cwd=out,capture_output=True,timeout=140,env=dict(os.environ,TEMP=str(out),TMP=str(out)))
with (out/'compile.log').open('xb') as f:f.write(res.stdout+res.stderr)
write('exit.json',dict(returncode=res.returncode,stdout=pin(res.stdout),stderr=pin(res.stderr),log=seal(out/'compile.log')))
if res.returncode:
    print('cl failed',res.returncode,(res.stdout+res.stderr)[-900:])
    sys.exit(res.returncode)
print('cl completed',tc['vctools'],tc['sdk'],seal(out/'probe.exe'))
