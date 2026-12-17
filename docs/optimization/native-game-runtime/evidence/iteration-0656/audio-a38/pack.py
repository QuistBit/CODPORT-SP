from pathlib import Path
import hashlib,json,sys,zipfile
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
def pack(w,dest):
    old=json.loads((here.parent/'audio-a37/RESULT.json').read_bytes())['readers']
    result={}
    for name,fn,mod in [('training','train','train37'),('link','details','link37')]:
        p=w/'a37'/(name+'37.pyz')
        assert sha(p.read_bytes())==old[p.name]['sha256']
        q=dest/(name+'38.pyz')
        with zipfile.ZipFile(p) as src,zipfile.ZipFile(q,'x',compression=zipfile.ZIP_STORED) as target:
            for k in src.namelist():
                assert '/' not in k and k.endswith('.py')
                data=src.read(k)
                if k=='join.py':
                    check=b'assert key in index and c[:20]==index[key][:20]'
                    assert data.count(check)==1
                    data=data.replace(check,b'assert key in index and (tuple(index[key][:20]),tuple(c[:20])) in certified_pairs')
                    data+=b'\ncertified_pairs=set()\n'
                target.writestr(zipfile.ZipInfo(mod+'.py' if k=='__main__.py' else k),data)
            for k,out in [('main38.py','__main__.py'),('wire38.py','wire38.py')]:
                data=(here/k).read_bytes().replace(b'\r\n',b'\n').replace(b'ENTRY()',fn.encode()+b'()')
                target.writestr(zipfile.ZipInfo(out),data)
        result[q.name]=sha(q.read_bytes())
    return result
if __name__=='__main__':print(json.dumps(pack(Path(sys.argv[1]),Path(sys.argv[2]))))
