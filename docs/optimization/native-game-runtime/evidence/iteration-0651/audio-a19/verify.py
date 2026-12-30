"""Read-only validation of the A19 transfer or complete local build."""
import hashlib,json,re,struct,sys
from pathlib import Path
if not __debug__:
    raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_bytes())

def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def inspect(path):
    data=path.read_bytes()
    receipt=read(here/'RESULT.json')
    assert pin(data)==receipt['engine']!=receipt['control']
    i=struct.unpack_from('<I',data,60)[0]
    assert data[:2]==b'MZ' and data[i:i+4]==b'PE\x00\x00'
    assert struct.unpack_from('<H',data,i+4)[0]==0x14c
    assert struct.unpack_from('<H',data,i+24)[0]==0x10b
    for marker in (b'[A18 ADD]',b'[A16 LIFE]',b'[A01 STOP]',b'[A07] %s n=%llu j=%u total=%u lost=%u',
                   b's_e0331Pcm',b'bound=%d seen=%llu nz=%llu'):
        assert data.count(marker)==1
    assert receipt['abi']==[86,61] and receipt['protocol']==61
    assert not any(receipt['return_codes'].values())
    return receipt

def symbols(d):
    logs=d.parent/'logs'
    text=(d/'engine.map').read_text(errors='replace')
    groups={'snd_dma':['A18_Bind','A18_Tag','S_Cod1LoadedMix','S_Cod1LoopStream','S_Update_Mix'],
            'snd_mix':['A18_Integer','A18_Loop','A18_Paint','S_Cod1LoadedPaint','S_PaintChannels']}
    for obj,labels in groups.items():
        for label in labels:
            assert len(re.findall(r'\s_'+label+r'\s+[0-9a-fA-F]+\s+f\s+'+obj+r'\.obj\s*$',text,re.M))==1,label
        rows=(logs/('symbols-'+obj+'.log')).read_text(errors='replace')
        row,=[r for r in rows.splitlines() if r.endswith('| _A18_Paint')]
        assert 'External' in row and ('UNDEF' in row)==(obj=='snd_dma')
    return groups

def full(receipt,nr,d):
    from prepare import prepare
    logs=d.parent/'logs'
    assert prepare(nr,d,'compiled')==receipt['closure']
    assert symbols(d)==receipt['symbols']
    for name,h in receipt['objects'].items():
        assert pin((d/'obj'/name).read_bytes())==h
    for k,h in receipt['drivers'].items():
        assert pin((logs/('abi-'+k+'.log')).read_bytes())==h
    for key,h in receipt['baselines'].items():
        for suffix in ('before','after'):
            assert pin((logs/(key+'-'+suffix+'.log')).read_bytes())==h
    for name,rc in receipt['return_codes'].items():
        assert int((logs/(name+'.rc')).read_text())==rc==0
        if name.startswith('compile-') or name=='link':
            assert not re.search(rb'(?:warning|error) (?:LNK|C)\d+', (logs/(name+'.log')).read_bytes())

if __name__=='__main__':
    receipt=inspect(Path(sys.argv[1]))
    if len(sys.argv)>2:
        nr,d=(Path(x).resolve() for x in sys.argv[2:])
        full(receipt,nr,d)
    print('PASS ENGINE',receipt['engine'])
