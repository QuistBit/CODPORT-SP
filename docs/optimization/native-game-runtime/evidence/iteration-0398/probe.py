"""Compose the E0396 clip witness with the staged collision consumer."""
import hashlib
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0398')
e=Path(__file__).resolve().parent
def read(name,sha):
    b=(w.parent/'iteration-0394'/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==sha
    return b
f=read('frame_clip.c','f1b85478bf16b28ddce885e88340bccdb2f9d6f51ab583ee3d6bd3f6b78f708b').decode()
s=read('session_clip.c','f8a47cd3c05d32d2d6dd3c64993212aa5b7404c4cad7381d173578fa51e65a6e')
clip=read('input.local','19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704')
f=f.replace('static c1ar14Root_t *root;', (e/'cases.inc').read_text(encoding="utf-8").strip()+'\nstatic c1ar14Root_t *root;')
f=f.replace('    Resources();','    Resources();SetPhysics();')
f=f.replace('        VerifyClock(control?.53f:.59f,!control);','        CheckPhysics(1);\n        VerifyClock(control?.53f:.59f,!control);')
f=f.replace('        VerifyClock(.53f,0);','        CheckPhysics(0);\n        VerifyClock(.53f,0);',1)
f=f.replace('int main(void) {','int main(int argc,char **argv) {').replace('    for(backend=', '''    CHECK(argc==2 && (values=fopen(argv[1],"wb"))!=NULL);
    CheckOriginal();
    for(backend=''')
f=f.replace('    puts("PASS typed PredictAnim VM waittill and post-End playback");','    CHECK(!fclose(values));puts("PASS private physics");')
for name,data in [('frame_probe.c',f.encode()),('session_probe.c',s),('input.local',clip)]:
    path=w/name
    if path.exists():assert path.read_bytes()==data
    else:path.write_bytes(data)
