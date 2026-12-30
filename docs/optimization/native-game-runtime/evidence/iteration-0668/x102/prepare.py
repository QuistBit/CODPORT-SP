"""Keep X100 through first native Step only. No drain or VM."""
from pathlib import Path
import sys, subprocess, hashlib, json
if not __debug__:
    raise RuntimeError('checks required')
here=Path(__file__).parent
base=Path('build/worker/x100/c').resolve()
out=Path(sys.argv[1]).resolve()
assert out.parent==base.parents[1]/'x102'
subprocess.run([sys.executable,'-I','-B',str(here.parent/'x100/prepare.py'),str(base),'deps'],check=True)
raw=(base/'probe.c').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='db361c7187f54c095d4bc79c85de35a3da36e8beecd63421c79dd727a78c942b'
s=raw.decode()
def replace(start,end,value):
    global s
    assert s.count(start)==1,start
    i=s.index(start)
    s=s[:i]+value+s[s.index(end,i):]

replace('static void ActorFaceFramePoison(', 'static void setup(void){', '')
replace('static void seed99(', 'static int transfer(', (here/'fixture.inc').read_text('utf-8-sig')+'\n')
replace(' seed99(r,1660,', ' a->nativeData.entity.nativeEntityFlags=', '')
replace(' f->runtime=18;', ' c->owner=provider.entity;', ''' f->runtime=18;f->catalog=22;f->identity=27;
 install102(k,r,1660,"outside");
 install102(k,r,old,"previous");
 if(clip==old)r->nodes[clip].phase=r->nodes[clip].oldPhase=1;
''')
replace('  unsigned parent=i==801?', '  cod1GenericDefinitions[i].parent=', '''  unsigned parent=i==1660?1614:i==801?5:i==879?801:(i>=880&&i<=900)?879:0;
''')
replace('  bank[i].bones=1;', '  CHECK(C1ANM14_Build', '''  bank[i].bones=1;
  if(n==1660){
   bank[i].noteCount=1;strcpy(bank[i].notes[0].name,"dialogue");bank[i].notes[0].frame=5;
  }
''')
replace('  exercise(k,old,clip);','  free(cod1NormalRecords[1]);','  first102(k,r,clip,native);\n')
replace('  compare(pairs', ' return 0;\n}\n', '''  CHECK(!memcmp(history,history+1,sizeof(history[0])));
  printf("%u->%u registered neighbor=0 clip=0 imported=0 first_step=0 equal\\n",pairs[i][0],pairs[i][1]);
 }
''')
assert 'seed99' not in s and 'FaceFrameDrain' not in s
files={p.name:p.read_bytes() for p in base.glob('*.h')}
files['probe.c']=s.encode()
if len(sys.argv)==2:
    out.mkdir()
    for name,data in files.items():
        (out/name).write_bytes(data)
else:
    for name,data in files.items():
        assert (out/name).read_bytes()==data
    def deps(path):
        d=json.loads((path/'deps.json').read_bytes())['Data']
        assert Path(d['Source'])==path/'probe.c'
        return {Path(p).name if Path(p).parent==path else Path(p) for p in d['Includes']}
    assert deps(out)==deps(base)
print('X102',hashlib.sha256(files['probe.c']).hexdigest())
