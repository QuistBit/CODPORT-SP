from pathlib import Path
w=Path('build/native-game-runtime/iteration-0638')
s=(w/'delete.c').read_text('utf-8-sig')
assert s.count('    req.entity=target;req.now_ms=3150;')==1
front=s[:s.index('    req.entity=target;req.now_ms=3150;')].rstrip()+'\n}\n'
front=front.replace('static void deletion(', 'static void setup_item(')
data=front.encode()
p=w/'entity-setup.inc'
if not p.exists() and __name__!='verify':p.write_bytes(data)
assert p.read_bytes()==data
