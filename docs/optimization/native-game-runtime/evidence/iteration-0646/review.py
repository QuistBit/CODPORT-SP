"""Audit the local worker submission against the supplied, read-only module and package."""
from pathlib import Path
import hashlib,json,subprocess as sp,sys
e=Path(__file__).parent
w=Path('build/native-game-runtime/iteration-0646')
base=w.parent/'iteration-0644'
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def read(p):return json.loads(p.read_bytes())
def main():
    assert __debug__ and len(sys.argv)==3
    dll=Path('build/native-campaign-runtime/e0340-original-wire/runtime/gamex86.dll')
    binary=Path(sys.argv[2])
    assets=Path(sys.argv[1])
    pins=read(e/'PEERS.json')
    assert set(pins)==set(["motion-m14/static.py","motion-m14/experiment.py","motion-m06/pins.json"])
    for k,item in pins.items():
        assert item==dict(sha='7e735ce3add1669d8e0705521f773b507bec8021',**pin(lf(e/k)))
    out=dict(inputs=pins,module=pin(dll.read_bytes()),dumpbin=pin(binary.read_bytes()),pak4=pin((assets/'pak4.pk3').read_bytes()),checks={})
    assert out['dumpbin']['sha256']=='12736faca82117d653b92cbc3b64f43e84a8637411a5eedf46894eb7e42a8f69'
    for k,args in [('static',[dll,binary]),('experiment',[base,assets])]:
        path=e/'motion-m14'/(k+'.py')
        x=sp.run([sys.executable,'-B',path,*args],stdout=sp.PIPE,stderr=sp.STDOUT,timeout=60)
        print(k,x.returncode,x.stdout.decode(errors='replace')[-700:],flush=True)
        assert not x.returncode
        out['checks'][k]=dict(exit_code=x.returncode,output=pin(x.stdout))
    assert out['dumpbin']==pin(binary.read_bytes()) and out['module']==pin(dll.read_bytes())
    buf=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
    file=e/'REVIEW.json'
    if e.resolve()==w.resolve() and not file.exists():file.write_bytes(buf)
    assert lf(file)==buf
if __name__=='__main__':main()
