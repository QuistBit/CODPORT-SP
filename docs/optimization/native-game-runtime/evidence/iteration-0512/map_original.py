from pathlib import Path
import hashlib,json
e=Path('docs/optimization/native-game-runtime/evidence/iteration-0488')
text=(e/'original.py').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(text).hexdigest()==json.loads((e/'MANIFEST.json').read_bytes())['files']['original.py']['sha256']
exec(text.decode().split("exec(compile(")[0])
s=change(s,'iteration-0488','iteration-0512')
s=change(s,'109:7','109:7,100:7')
s=change(s,'if op==109:assert','if op in (109,100):assert')
s=change(s,"int(label.endswith('restart'))","int(op==100)")
s=change(s,'            execute(0x20037580,slot)','            execute(0x20037250,slot)')
s=change(s,'[109]*10','[109,100,100,100,100]*2')
s=change(s,"(w/'REFERENCE.json')","(w/'MAP.json')")
exec(compile(s,'E0514_map_sequence','exec'))
assert all(v['match'][1] for v in comparisons)
