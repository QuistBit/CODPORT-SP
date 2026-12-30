from pathlib import Path
import json, hashlib, subprocess, re, sys, os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0668'
where=Path(__file__).resolve().parent
parent='de7e0f8b1960eb413ae8cfbe9f4e4ffd847c3f49'
active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
proposal='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
old='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
prev='9ac023f63f760d4de3f3733bccf8baa3caafea53'
lab=w/'lab'
worker=lab/'build/worker'
def git(*args):return subprocess.check_output(['git',*args])
def value(*args):return git(*args).decode().strip()
def rev(item):return value('rev-parse',item)
def hashbytes(data):return hashlib.sha256(data).hexdigest()
def pin(data):return dict(bytes=len(data),sha256=hashbytes(data))
def seal(path):return pin(path.read_bytes())
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def lf(data):return data.replace(b'\r\n',b'\n')
def read(path):return json.loads(path.read_bytes())
def put(path,data):
    if path.exists():assert path.read_bytes()==data,path
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(data)
def write(path,record):put(path,(json.dumps(record,indent=2,sort_keys=True)+'\n').encode())
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert value('branch','--show-current')=='optimization/native-game-runtime'
    assert not git('status','--porcelain')
def historic(n,name):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/name).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][name],name
    return json.loads(data)
prior=historic(667,'BUILD_INPUTS.json')
source=historic(666,'BUILD_INPUTS.json')
assert active==rev(parent+':src')==rev(prev+':src')==source['src_tree']==prior['src_tree']
assert tools==rev(parent+':tools')==source['tools_tree']==prior['tools_tree']
assert proposal==prior['proposed_src']==source['proposed_src']
assert prior['game']==source['game'] and not prior['integrated'] and not prior['gameplay_accepted']
assert prior['whole_training'] and not prior['matched_work'] and not prior['animation_equivalence']

import ast
worker_sha='18f477c26ad50e8e3fdd5809d6783988eeb69ef4'
if __name__=='__main__' and sys.argv[1:]==['--collect']:
    check_base()
    for f in ('fixture.inc','prepare.py'):
        origin=worker_sha+':docs/coordination/work/x103/'+f
        s=git('show',origin)
        assert blob(s)==rev(origin) and lf(s)==s and b'\0' not in s
        if f.endswith('.py'):ast.parse(s,filename=f)
        put(w/'x103'/f,s)
    sys.exit(0)
assert len(sys.argv)==3
lab=Path(sys.argv[1]).resolve(strict=True)
out=Path(sys.argv[2]).resolve()
assert out.parent==lab.parent and out.name.startswith('joint-life') and not out.exists()
assert out.is_relative_to(root/'build/native-game-runtime')
space=out.with_name(out.name+'-source')
assert not space.exists()
for f,oid in [('fixture.inc','975e3f058a539dce8510a23bf90675d76612904d'),('prepare.py','61c90845d850f8c8ba48782c6d67eb26cec22aa7')]:
    assert blob(lf((where/'x103'/f).read_bytes()))==oid
for f in ('types.inc','candidate.inc'):
    k='build/worker/x87/stand/'+f
    assert seal(lab/k)==read(lab/'PROJECTION.json')['inputs'][k]
    put(space/k,(lab/k).read_bytes())
dst=space/'build/worker/x103/official'
dst.parent.mkdir(parents=True)
subprocess.run([sys.executable,'-I','-B',where/'x103/prepare.py',dst],cwd=space,check=True)
original=(dst/'probe.c').read_bytes()
assert hashbytes(original)=='c38208c69e4a73e853ec0e3d138e836d6163a44213c90a78884bbb99a48e957e'
s=original.decode()
assert s.count('int main(void){')==1
# New risk: a stale successful Prepare may survive a re-entry at exactly
# the same book-keeping values. Exercise the active gate and replacement.
s=s[:s.index('int main(void){')]+r'''int main(void){
 c1ago14Prepared_t *p=&cod1GenericSourceOrder;
 unsigned i;
 CHECK(prepare(3));
 cod1EntityActive=0;test(1,1,0);cod1EntityActive=1;
 cod1GenericReceipt=cod1TurretAnimationReceipt=7;
 test(1,0,0);
 cod1GenericReceipt=cod1TurretAnimationReceipt=1;
 CHECK(ActorCurrentRootPrepared()==p);
 C1AGO14_Retire(p);
 CHECK(!p->ready&&!p->epoch&&!p->receipt&&!p->count&&!ActorCurrentRootPrepared());
 test(1,1,0);
 CHECK(prepare(2));test(N-2,0,1);
 for(i=0;i<2;i++){
  C1AGO14_Retire(p);
  CHECK(!ActorCurrentRootPrepared());
  CHECK(prepare(1));
  test(63,i,1);
  CHECK(!C1AGO14_Prepare(p,cod1GenericDefinitions,N+1,cod1GenericEpoch,cod1GenericReceipt));
  CHECK(!ActorCurrentRootPrepared()&&!p->ready&&!p->count);
  test(63,i,0);
  CHECK(prepare(3));test(1,i,1);
  C1AGO14_Retire(p);
 }
 CHECK(!prepare(4)&&!p->ready);test(2,0,0);
 CHECK(prepare(2));test(N-2,1,1);
 printf("reload masks=%u identical removals=%u\n",passes,events);
 return 0;
}
'''
pins={}
for p in dst.iterdir():
    assert p.suffix in ('.h','.c')
    raw=s.encode() if p.suffix=='.c' else p.read_bytes()
    if p.suffix=='.h':assert raw==git('show',parent+':src/qcommon/'+p.name)
    put(out/p.name,raw)
    pins[p.name]=pin(raw)
write(out/'prepared.json',pins)
print('catalog retirement and reuse projection',len(pins),pins['probe.c'])
