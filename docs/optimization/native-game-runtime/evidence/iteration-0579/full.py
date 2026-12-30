from pathlib import Path
import json,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0449/build.py'
def checked(p):
    data=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
    return data.decode('utf-8-sig')
source=checked(p)
b=json.loads(checked(ev/'iteration-0519/BUILD_INPUTS.json'))
assert hashlib.sha256((ev/'iteration-0101/build_proposal_game.py').read_bytes()).hexdigest()==b['inputs']['build_proposal_game.py']['sha256']
exec(source.replace('iteration-0449','iteration-0579'))
