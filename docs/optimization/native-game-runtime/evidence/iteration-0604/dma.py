from pathlib import Path
import runpy,json
source=Path(__file__).parent
checked=runpy.run_path(str(source/'pcm.py'),run_name='verify')
w=checked['w']
record=checked['record']
tree=checked['tree']
pin,seal=checked['pin'],checked['seal']
def check():
    items={}
    for name in ('plain','asan'):
        folder=w/name
        sources=list((folder/'deps').glob('*.json'))
        assert {k.name for k in sources}==({'entry.c.json'} if name=='plain' else {'entry.c.json','win_snd.c.json'})
        actual={}
        for p in sources:
            data=json.loads(p.read_bytes())['Data']
            for k in [data['Source']]+data['Includes']:
                f=Path(k).resolve()
                if f.is_relative_to(tree):
                    local=f.relative_to(tree).as_posix().lower()
                    assert seal(f)==checked['patched'][local]
                    actual[local]=seal(f)
                elif f==(w/'entry.c'):actual['entry.c']=seal(f)
                else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
        assert 'src/client/snd_local.h' in actual and 'src/win32/win_local.h' in actual
        if name=='asan':assert {'src/win32/e0331_pcm.inc','src/win32/win_snd.c'}<=set(actual)
        log=(folder/'entry.log').read_bytes()
        assert b'error' not in log and b'warning C' not in log
        lines=(folder/'result.txt').read_text('ascii').splitlines()
        assert lines==[f'PASS DMA rate={rate} committed=384 cursor=768 init={i} opt_in={i}' for i,rate in enumerate((22050,44100,11025,22050),1)]
        items[name]=dict(dependencies=checked['aggregate'](actual),input_count=len(actual),log=pin(log),
            result=seal(folder/'result.txt'),binary=seal(folder/'entry.exe'),
            platform_object=seal((folder if name=='asan' else w/'pcm/obj')/'win_snd.obj'))
    assert items['plain']['result']==items['asan']['result']
    assert items['plain']['platform_object']==record['rebuilt']['win_snd.obj']
    return dict(cases=4,rates=[22050,44100,11025,22050],per_case_frames=384,
        committed_only=True,actual_qpc=True,system_audio_opened=False,device_audibility_verified=False,results=items)
test=check()
data=(json.dumps(test,indent=2,sort_keys=True)+'\n').encode()
p=w/'DMA.json'
if __name__=='verify':assert p.read_bytes()==data
else:
    if p.exists():assert p.read_bytes()==data
    else:
        with p.open('xb') as f:f.write(data)
print('DMA verified',test['rates'])
