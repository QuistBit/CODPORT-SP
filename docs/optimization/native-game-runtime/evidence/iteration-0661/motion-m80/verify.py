"""Read local historical M75 checkpoints and verify exact path-qualified receipts."""
import hashlib, json, subprocess, sys
from pathlib import Path

if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
W=Path('build/worker')
A=W/'m75'
B=A/'final'
M=Path('docs/coordination/work/motion-m75')
commit='a0c7edfcdc1bf6028653fc64a6e7c5297a4c57e2'
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):return dict(path=p.as_posix(),sha256=sha(p.read_bytes()),bytes=p.stat().st_size)
def keyed(entries,path):
    hits=[e for e in entries if e['path']==path.as_posix()]
    assert len(hits)==1 and hits[0]==pin(path),path
    return hits[0]

records=[]
ops={}
for label,key in [
    ('prepare','1b23787268f752d5f4565d18d2c1e9aa15c8735353c31e42da1948f329bea0bf'),
    ('bindings','f4fbf0bcd3c4ba6456df878cee0a190ab365c1fd48755cf6bb9a0c7780d7fc60'),
    ('full','d930556a4a1a0626b2c047ee7ed15633df16c7df7fca0241d6d8d02460ab572b'),
    ('cases','434db90c73fef8d68b42588a3c5588d581f86ff528edd3287fc53ba3acad5e6a'),
    ('final_sources','d940873fa335b1f88d8f38e417e74fab311079a20d1af939518959f2577b5f15'),
    ('final_x86','7529adb25f25f2f433b095d5a5e24c59e73ee768650aa3b8492827e016c7b799'),
    ('final_run','64a3d96862fae6b582cfe4f0a95acb53cd24447163cccbd4e908be5ec9ba87a4'),
    ('review','c57dd3c39eec5c595cbe50e1e251e57c121e83ea81bc853e21e48f0728bede00'),
    ('commit','26a5d039894abcb69f7e545a8a15c93998b99445e908e099205a1af4dd983f0e')]:
    raw=(W/'checkpoint-history'/(key+'.json')).read_bytes()
    assert sha(raw)==key
    cp=json.loads(raw)
    op=ops[label]=cp['last_operation']
    assert (op['name'],op['exit_code'],op['status'])==(label,0,'completed')
    assert not records or records[-1]['utc']<cp['updated_utc']
    path=Path(op['logs'][0])
    records.append(dict(name=label,utc=cp['updated_utc'],rc=0,checkpoint=key,log=keyed(op['outputs'],path)))
assert cp['head_sha']==commit
receipt=M/'receipt.json'
r=json.loads(receipt.read_bytes())
for p in (receipt,M/'fixture.c',M/'prepare.py'):
    assert subprocess.check_output(['git','show',commit+':'+p.as_posix()])==p.read_bytes().replace(b'\r\n',b'\n')
for product,build,run in [(A,'full','cases'),(B,'final_x86','final_run')]:
    fragments=json.loads((product/'sources.json').read_bytes())['fragments']
    keyed(ops[build]['outputs'],product/'sources.json')
    for n,h in fragments.items():
        if product==A and n=='fixture.c':
            keyed(ops['prepare']['outputs'],A/'sources.json')
            old=next(e for e in ops['prepare']['outputs'] if e['path']==(A/n).as_posix())
            assert old['sha256']==h and old['bytes']==10 and h!=pin(A/n)['sha256']
            mid=next(e for e in ops['bindings']['outputs'] if e['path']==old['path'])
            assert mid in ops['full']['inputs'] and mid['bytes']==5599
            continue
        assert keyed(ops[build]['inputs'],product/n)['sha256']==h
        keyed(ops[build]['outputs'],product/n)
    for n in ('fixture.c','m75.exe','fixture.obj'):
        keyed(ops[build]['outputs'],product/n)
        keyed(ops[run]['inputs'],product/n)
        keyed(ops[run]['outputs'],product/n)
        keyed(cp['artifacts'],product/n)
    if product==B:
        assert fragments==r['fragments']
        for n in fragments:keyed(ops['final_sources']['outputs'],product/n)
        assert not any(e['path']==(product/'m75.exe').as_posix() for e in ops[build]['inputs'])
    else:
        assert [n for n,h in fragments.items() if h!=r['fragments'][n]]==['fixture.c']
assert (B/'fixture.c').read_bytes()==(M/'fixture.c').read_bytes()
assert b'ActorReserve(&replacement,&next' in (B/'fixture.c').read_bytes()
assert b'ActorReserve(&replacement,&next' not in (A/'fixture.c').read_bytes()
assert pin(B/'m75.exe')['sha256']==r['executable']
compiler_log=B/Path(ops['final_x86']['logs'][0]).name
keyed(ops['final_x86']['outputs'],compiler_log)
text=compiler_log.read_text(encoding='utf8',errors='replace').replace('\\','/')
for n in r['fragments']:
    if n!='fixture.c':assert (B/n).as_posix() in text
for label in ('final_run','review','commit'):keyed(ops[label]['outputs'],receipt)
assert r['executable'] in Path(ops['review']['logs'][0]).read_text()
assert r['compiler_rc']==r['test_rc']==0
for label in ('cases','final_run'):
    lines=Path(ops[label]['logs'][0]).read_text().splitlines()
    result=[l for l in lines if l.startswith(('failure=','success '))]
    assert len(result)==5 and sha(('\r\n'.join(result)+'\r\n').encode())==r['test_stdout']
out=dict(m75=commit,receipt=pin(receipt),records=records,compiler_log=pin(compiler_log),
         intermediate=[pin(A/n) for n in ('fixture.c','fixture.obj','m75.exe','sources.json')],
         authoritative=[pin(B/n) for n in ('fixture.c','fixture.obj','m75.exe','sources.json')],
         superseded_root_manifest_fixture=old, superseded_binding_fixture=mid,
         same_stdout_crlf=r['test_stdout'],scope='Historical build and test receipts. No recorded launch argv.')
dest=here/'correction.json'
if sys.argv[1:]==['--record'] and not dest.exists():
    dest.write_bytes((json.dumps(out,indent=2,sort_keys=True)+'\n').encode())
assert json.loads(dest.read_bytes())==out
print('M75 verified 9 historical checkpoints, two distinct pairs, final receipt and 5 output lines')
