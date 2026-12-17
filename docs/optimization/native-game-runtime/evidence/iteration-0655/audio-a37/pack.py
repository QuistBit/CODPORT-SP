"""Repackage immutable A34 and A36 readers. Only A28C and total bounds change."""
from pathlib import Path
import json,sys,hashlib,zipfile
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def patch(name,blob):
    cols={'join.py':[(b'len(rows)+1<=1024',b"len(rows)+1<=(32768 if tag==b'[A28C]' else 1024)"),
                     (b'len(tagged)<2310',b'len(tagged)<34054')],
          'read29.py':[(b'len(lines)<=3336',b'len(lines)<=35080')],
          'read30.py':[(b'len(tagged)<6700',b'len(tagged)<38444')],
          'offline.py':[(b'len(tagged)<6700',b'len(tagged)<38444')],
          'training':[(b'len(lines)<7000',b'len(lines)<38744')],
          'link':[(b'len(lines)<2310',b'len(lines)<34054')]}
    for old,new in cols.get(name,[]):
        assert blob.count(old)==1,name
        blob=blob.replace(old,new)
    return blob
def pack(w,dest):
    results={}
    for stem,num in [('training','34'),('link','36')]:
        old=w/('a'+num)/(stem+num+'.pyz')
        assert sha(old.read_bytes())==read(here.parent/('audio-a'+num)/'RESULT.json')['reader']['sha256']
        new=dest/(stem+'37.pyz')
        with zipfile.ZipFile(old) as z,zipfile.ZipFile(new,'x',compression=zipfile.ZIP_STORED) as target:
            for name in z.namelist():
                assert '/' not in name and name.endswith('.py')
                blob=patch(stem if name=='__main__.py' else name,z.read(name))
                target.writestr(zipfile.ZipInfo(name),blob)
        results[new.name]=sha(new.read_bytes())
    return results
if __name__=='__main__':print(json.dumps(pack(Path(sys.argv[1]),Path(sys.argv[2]))))
