from pathlib import Path
import json,hashlib,subprocess
root=Path('docs/optimization/native-game-runtime/evidence/iteration-0376')
w=Path('build/native-game-runtime/iteration-0507')
for name in ['actor_route_probe.c','build_actor_route_probe.cmd','compare_route.py','NEXT_RETAIL_PATH.json','NEXT_RETAIL_CONSTRAINED_PATH.json']:
    data=(root/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((root/'MANIFEST.json').read_bytes())[name]['sha256']
    if name.endswith('.cmd'):data=data.replace(b'iteration-0376',b'iteration-0507')
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
if __name__!='verify':
    subprocess.run([str(w/'build_actor_route_probe.cmd')],check=True)
    subprocess.run(['python','-B',str(w/'compare_route.py')],check=True)
