from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from prepare import git, REV

def check_sources(d):
    for fixture, source, symbols in [
        ('eye_face_face_functions.inc','actor_face_tags.inc',
         ['static int ActorFaceTagMatrixRead(', 'int G_Cod1ActorFaceTagMatrix(', 'int G_Cod1ActorFaceTagWorld(']),
        ('eye_face_eye.inc','actor_look_host.inc',
         ['static int ActorLookTagWorld(', 'static int ActorLookPreparePose(', 'static int ActorLookBegin('])]:
        text = git('show',REV+':src/game/gsc_host/g_cod1_'+source).decode('latin1')
        for symbol in symbols:
            pos = text.index(symbol)
            assert text[pos:text.index('\n}',pos)+2] in (d/fixture).read_text(), symbol

from pathlib import Path
import json, sys, re, hashlib, subprocess
source = Path(__file__).with_name('probe.cmd').read_text()
if not __debug__:
    raise RuntimeError('Assertions required')
for i,name in enumerate(('stock','private')):
    d = (Path(sys.argv[1])/name).resolve()
    check_sources(d)
    script = d/'pp.cmd'
    assert not script.exists()
    script.write_text(source[:source.index('/sourceDependencies')].replace(
        'if exist driver.exe exit /b 3','')+'/EP test.c\nexit /b %errorlevel%\n')
    p = subprocess.run(['cmd','/d','/c',str(script),str(d)],capture_output=True)
    print(name,p.returncode,p.stderr.decode(errors='replace')[:300])
    assert p.returncode==0
    body = re.sub(rb'\s+',b'',p.stdout)
    assert body.count(b'staticintC1AAW14_SetWeightInner(')==1
    assert body.count(b'staticintOracleInner(')==1
    target = body.split(b'staticintC1AAW14_SetWeightInner(',1)[1].split(b'staticintC1AAW14_SetWeight(',1)[0]
    oracle = body.split(b'staticintOracleInner(',1)[1].split(b'staticintOracle(',1)[0]
    assert (b'memcpy(scratch,n+target,' in target)==bool(i)
    assert (b'memcpy(stage,n,count*' in target)==(not i)
    assert b'memcpy(stage,n,count*' in oracle and b'scratch' not in oracle
    assert b'if(!CountWrite(' in body
    deps = json.loads((d/'deps.json').read_bytes())['Data']['Includes']
    local = [Path(p) for p in deps if Path(p).is_relative_to(d)]
    assert all(Path(p).is_relative_to(d) or Path(p).is_relative_to('C:/Program Files') or
               Path(p).is_relative_to('C:/Program Files (x86)') for p in deps)
    print('preprocessor',hashlib.sha256(target).hexdigest(),'stock oracle',
          hashlib.sha256(oracle).hexdigest(),'local',len(local),'total',len(deps))
