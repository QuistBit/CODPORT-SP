"""Client tag isolation under maximal-width unrelated lines, not a GAME reader."""
import runpy
import sys
from stage import limits,work

sys.path.insert(0,str(work/'x73'))
fixture=runpy.run_path(str(work/'x73/controls.py'))
import gates
from clock73 import audit
from inspect71 import block

def packed(tag,n,k,w):
    for i in range(0,n,k):
        yield (f'[{tag}] R {i+1}'+(' ffffffff'*(w*min(k,n-i)))+'\n').encode()
    yield (f'[{tag}] E'.ljust(127)+'\n').encode()

params=[('A76',8192,24,2),('A64',32768,3,18),('A54',16384,6,9),('A52',16384,4,13)]
noise=b''.join(line for p in params for line in packed(*p))
assert noise.count(b'\n')==limits()['lines']-130 and max(map(len,noise.splitlines()))<512
raw,_=fixture['scene']()
data=noise+b''.join(b'\n'.join(line for line in raw.splitlines() if line.startswith(tag))+b'\n'
                    for tag in [b'[A38S]',b'[A30C]',b'[X71]',b'[A38C]',b'[A28C]'])
assert len(data)<limits()['file_limit']
assert list(audit(data,False))==list(audit(raw,False))
assert gates.audit(data,False)['submissions']==28
wide=('\n'.join(fixture['emit']('X71',[[0xffffffff]*104]*64))+'\n').encode()
assert len(block(noise+wide,b'[X71]',2,52,64))==64
assert len(noise+wide)<=limits()['bytes_lf']
for broken in (data+wide,data.replace(b'[X71] R 1 1 ',b'[missing] ')):
    try:
        list(audit(broken,False))
    except AssertionError:
        continue
    raise AssertionError('missing or duplicate block accepted')
print('X72 and X73 agree with 18096 unrelated lines; X71 64 records, max LF line',
      max(map(len,wide.splitlines(True))), 'bytes; duplicate and loss rejected')
