"""A63 hidden ancestor experiment on verified text inputs, no stored game payload."""
from pathlib import Path
import collections,hashlib,json,re,struct,subprocess,sys,zipfile
if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
def topology(package):
    with zipfile.ZipFile(package) as z:
        data=z.read('animtrees/generic_human.atr')
    assert hashlib.sha256(data).hexdigest()=='9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'
    plain=re.sub(rb'//[^\n]*|/\*.*?\*/',b' ',data,flags=re.S)
    tokens=re.findall(rb'[A-Za-z_][A-Za-z0-9_]*|[{}:]|\S',plain)
    parent=[0]
    stack=[0]
    children=collections.Counter()
    flags={}
    i=0
    while i<len(tokens):
        token=tokens[i]
        i+=1
        if token==b'}':
            assert len(stack)>1
            stack.pop()
            continue
        assert re.fullmatch(rb'[A-Za-z_][A-Za-z0-9_]*',token)
        n=len(parent)
        parent.append(stack[-1])
        children[stack[-1]]+=1
        if tokens[i:i+1]==[b':']:
            i+=1
            while tokens[i]!=b'{':
                assert tokens[i] in (b'complete',b'loopsync',b'nonloopsync')
                flags[n]=flags.get(n,0)|{b'complete':8,b'loopsync':1,b'nonloopsync':2}[tokens[i]]
                i+=1
        if tokens[i:i+1]==[b'{']:
            stack.append(n)
            i+=1
    assert stack==[0] and len(parent)==2078
    defs=[]
    for i,p in enumerate(parent):
        flag=flags.get(i,0)
        k=i
        mode=0
        while k:
            explicit=flags.get(k,0)&3
            if explicit:
                assert not mode and explicit!=3
                mode=explicit
            k=parent[k]
        if flag&3:
            flag|=4
        elif children[i]:
            flag|=mode
        defs.append((p,children[i],flag))
    assert [defs[i] for i in [0,4,5,254,255,281,282,283,284]]==[
        (0,6,0),(0,2,0),(4,54,0),(5,3,0),(254,19,0),(254,1,0),(281,0,0),(254,1,0),(283,0,0)]
    return b''.join(struct.pack('<III',*row) for row in defs)

log,archive,d=map(Path,sys.argv[1:])
raw=log.read_bytes()
assert len(raw)==5395499 and hashlib.sha256(raw).hexdigest()=='beb077a44abccf87d634c796f25434cffc8e7df35705a6998876c9dad9e0029f'
with archive.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='3c9cdf736a82d7ed1e0307b90fb2cfb32688a80666c3e7856710973856b890b1'
defs=topology(archive)
rows=[struct.unpack('>96I',bytes.fromhex(s.decode())) for s in re.findall(rb'\[A63\] ([0-9a-f]{768})\r?\n',raw)]
assert len(rows)==raw.count(b'[A63]')==28
for i,r in enumerate(rows,1):
    h=2166136261
    for v in r[:-1]:
        h=((h^v)*16777619)&0xffffffff
    assert h==r[-1] and r[0]==i
    assert r[20:25]==(282,284,283,255,281) and r[31:34]==(3,2,1)
    assert r[28:31]==(0x3f800000,0x3dcccccd,0x3f800000)
    assert all(r[j:j+2]==(0,0) for j in range(37,95,4))
    assert all(0<r[j]<=0x3f800000 for j in (55,63,67,71))
pins=json.loads((here/'pins.json').read_bytes())
deps=[Path(x) for x in json.loads((d/'deps.json').read_bytes())['Data']['Includes']]
for n,h in pins.items():
    if n.endswith('.h'):
        p=(d/Path(n).name).resolve()
        assert p in deps and hashlib.sha256(p.read_bytes()).hexdigest()==h
assert (d/'test.c').read_bytes()==(here/'probe.c').read_bytes()
payload=defs+b''.join(struct.pack('<96I',*r) for r in rows)
print('input',hashlib.sha256(payload).hexdigest(),flush=True)
run=subprocess.run([str((d/'driver.exe').resolve())],cwd=d,input=payload,capture_output=True,timeout=20)
print('child_exit',run.returncode,run.stdout.decode().strip())
assert run.returncode==0 and b' 0 56 56 56 56 0. Identical recorded fields.' in run.stdout
