"""Verify the stock x86 caller bytes against its matching linker map and QPC GAME image."""
import argparse,hashlib,json,re,struct
from pathlib import Path

def records(path):
    items=[]
    for line in path.read_text(errors="replace").splitlines():
        m=re.match(r"\s*0001:[0-9a-f]+\s+(\S+)\s+([0-9a-f]+)\s+f\s+(\S+)",line,re.I)
        if m:items.append((int(m[2],16),m[1],m[3]))
    return sorted(set(items))

def code(image):
    nt=struct.unpack_from("<I",image,60)[0]
    n=struct.unpack_from("<H",image,nt+6)[0]
    optional=nt+24
    preferred=struct.unpack_from("<I",image,optional+28)[0]
    off=optional+struct.unpack_from("<H",image,nt+20)[0]
    for i in range(n):
        head=off+40*i
        if image[head:head+5]==b".text":
            va,count,raw=struct.unpack_from("<III",image,head+12)
            return preferred+va,image[raw:raw+count]
    raise ValueError("missing .text")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("game",type=Path);p.add_argument("map",type=Path)
    p.add_argument("output",type=Path);a=p.parse_args()
    game=a.game.read_bytes();sha=hashlib.sha256(game).hexdigest()
    assert sha=="bbc39cbc68bfe27ef3e6258b823f0b50433f92153494f2fcb85327a42ff2c9df"
    entries=records(a.map);base,text=code(game)
    wanted=["_GscTestRunnerFrame","_session_locomotion_execute","_locomotion_vm_execute"]
    found={}
    for name in wanted:
        start,_,_=next(i for i in entries if i[1]==name)
        limit=next(i[0] for i in entries if i[0]>start)
        found[name]=[start,limit]
    calls=[]
    for caller,callee in zip(wanted,wanted[1:]):
        start,limit=found[caller];target=found[callee][0]
        for at in range(start,limit-4):
            off=at-base
            if text[off]!=0xe8:continue
            if at+5+struct.unpack_from("<i",text,off+1)[0]==target:
                calls.append(dict(caller=caller,call=hex(at),bytes=text[off:off+5].hex(),target=hex(target),callee=callee,
                                  preceding_bytes=text[off-16:off].hex()))
    print(calls)
    a.output.write_text(json.dumps(dict(sha256=sha,map_sha256=hashlib.sha256(a.map.read_bytes()).hexdigest(),
                                       functions={k:list(map(hex,v)) for k,v in found.items()},calls=calls),indent=2)+"\n")
if __name__=="__main__":main()
