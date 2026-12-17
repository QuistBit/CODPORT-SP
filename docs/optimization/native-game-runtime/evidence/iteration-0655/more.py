from pathlib import Path
import runpy,subprocess,sys,json,hashlib
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0655')
root=Path(sys.argv[1])
commit='1a39427d3936c472b0528648aadda071895e69ad'
def git(*a):return subprocess.check_output(['git','-C',root,*a])
assert git('merge-base','--is-ancestor',commit,'HEAD')==b''
assert git('branch','--show-current').decode().strip()=='optimization/sp-audio-loop'
def pin(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
d=w/'audio-a35'
d.mkdir(exist_ok=True)
for k in ('course.py','windows.py','pack.py','RESULT.json'):
    p='docs/coordination/work/audio-a35/'+k
    raw=git('show',commit+':'+p).replace(b'\r\n',b'\n')
    assert raw==(root/p).read_bytes().replace(b'\r\n',b'\n')
    if not (d/k).exists():
        with (d/k).open('xb') as f:f.write(raw)
    assert (d/k).read_bytes()==raw
out=w/'course35.pyz'
r=subprocess.run([sys.executable,'-I','-B',d/'pack.py',out],check=True,capture_output=True)
assert r.returncode==0 and not r.stderr and r.stdout.decode().strip()==pin(out)['sha256']=='501a27c98148adaca3df191999e72f9b344598d90be9c6df2c4aaabc41f08ac0'
assert pin(out)==json.loads((d/'RESULT.json').read_bytes())['bindings']['course35.pyz']
print(commit,pin(out))
