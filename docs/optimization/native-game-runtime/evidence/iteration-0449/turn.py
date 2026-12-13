from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0449')
s=w/'candidate-src'
prior=Path('docs/optimization/native-game-runtime/evidence/iteration-0448')
pins=json.loads((prior/'MANIFEST.json').read_bytes())['files']
def old(name):
    data=(prior/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==pins[name]['sha256']
    return data.decode()
def save(name,code):
    if __name__=='verify':assert (w/name).read_bytes()==code.encode()
    else:(w/name).write_bytes(code.encode())
original=old('bg_cod1_prone_turn.h')
header=original.replace('    float yaw;\n','').replace('    pose->yaw=yaw;\n','')
header=header.replace('pose->yaw','ps->cod1ProneYaw').replace('if(!C1PT_Ground(m,pose,next,mask))return 0;', 'if(!C1PT_Ground(m,pose,next,mask))return 0;\n        ps->cod1ProneYaw=next;')
assert 'pose->yaw' not in header and header.count('ps->cod1ProneYaw=next')==1
save('bg_cod1_prone_turn.h',header)
geom=header.split('/* Called after command')[0].replace('#include "bg_cod1_link_cmd.h"','')
save('geometry.inc',geom+'#endif\n')
probe=old('probe.c').replace('pose={body,9,10,11}','pose={9,10,11}').replace('pose={0,9,10,11}','pose={9,10,11}')
probe=probe.replace('ps.cod1PronePitchValid=1;\n    ps.groundEntityNum','ps.cod1PronePitchValid=1;\n    ps.cod1ProneYaw=body;\n    ps.groundEntityNum').replace('pose.yaw','ps.cod1ProneYaw')
save('probe.c',probe.replace('"cases.inc"','"turn_cases.inc"'))
for name in ['original.json','coupled.json']:save('turn_'+name,old(name))
prep=old('prepare.py')
prep=prep[prep.index("code=(s/"):].replace('print(tree)','').replace("emit('cases.inc'","emit('turn_cases.inc'").replace("w/'original.json'","w/'turn_original.json'").replace("w/'coupled.json'","w/'turn_coupled.json'")
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
exec(prep)
if __name__=='verify':
    check=old('compare.py').replace('iteration-0448','iteration-0449').replace("w/'original.json'","w/'turn_original.json'").replace("w/'coupled.json'","w/'turn_coupled.json'")
    exec(check)
