from pathlib import Path
import runpy,sys,hashlib
w=Path('build/native-game-runtime/iteration-0602')
s=Path(__file__).parent
a=w/'owner-study/integration/approach'
paths={'approach.c':'delta.c','approach.cmd':'delta.cmd','edges.py':'edges.py','observe.py':'observe.py','APPROACH.json':'APPROACH.json'}
def same(p,q):return p.read_bytes().replace(b'\r\n',b'\n').rstrip()==q.read_bytes().replace(b'\r\n',b'\n').rstrip()
if len(sys.argv)==2 and sys.argv[1]=='prepare':
    assert not a.exists()
    a.mkdir(parents=True)
    for k,j in paths.items():
        if j.endswith('.json'):continue
        with (a/j).open('xb') as f:f.write((s/k).read_bytes())
else:
    for k,j in paths.items():
        if s.resolve()==w.resolve() and not (w/k).exists():
            with (w/k).open('xb') as f:f.write((a/j).read_bytes())
        assert same(w/k,a/j) and same(s/k,a/j),k
    assert hashlib.sha256((a/'APPROACH.json').read_bytes()).hexdigest()=='f52497ef4338d9dd37cf37696a329c3de4e69c0f9276b3f27c440b78e78f618d'
    runpy.run_path(str(a/'observe.py'),run_name='verify')
