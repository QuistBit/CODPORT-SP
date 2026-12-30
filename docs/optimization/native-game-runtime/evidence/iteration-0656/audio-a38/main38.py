"""Command-line entrypoint. A38 is required even if every A28 raw digest matches."""
from pathlib import Path
import argparse,sys,json,hashlib
import wire38
if not __debug__:raise RuntimeError('assertions required')
def train():
    import train37
    p=argparse.ArgumentParser()
    p.add_argument('log',type=Path);p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int)
    args=p.parse_args()
    with args.log.open('rb') as f,wire38.certified(f,args.first,args.last) as proof:
        f.seek(0)
        data=train37.parse(f,args.first,args.last)
        assert data['interval_sha256']==proof['interval']
        data['A38']=proof
        return data
def details():
    import link37
    raw=Path(sys.argv[1]).read_bytes()
    d=json.loads(raw)
    assert 'A38' in d and len(sys.argv)==3
    with Path(sys.argv[2]).open('rb') as f,wire38.certified(f,d['course']['first'],d['course']['last']) as proof:
        assert d['A38']==proof and d['interval_sha256']==proof['interval']
        f.seek(0)
        result=link37.analyse(d)
        link37.attach(result,d,f)
        result['input_sha256']=hashlib.sha256(raw).hexdigest()
        result['A38']=proof
        result['accepted']=True
        return result
try:data=ENTRY()
except (AssertionError,ValueError,TypeError,IndexError,KeyError,StopIteration,OverflowError) as err:
    data=dict(accepted=False,failures=['A38_or_chain'],issue=str(err) if isinstance(err,ValueError) and str(err).startswith('noncanonical word at ') else 'invalid or incomplete interval')
print(json.dumps(data))
sys.exit(0 if data['accepted'] else 2)
