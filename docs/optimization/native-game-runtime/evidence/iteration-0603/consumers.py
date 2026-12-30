from pathlib import Path
import runpy,re,json,hashlib
w=Path('build/native-game-runtime/iteration-0602')
s=w/'owner-study/integration'
earlier=w.parent/'iteration-0589/game-fields/bin'
old=Path('docs/optimization/native-game-runtime/evidence')
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
a=read(old/'iteration-0589/BUILD_INPUTS.json')
b=read(s/'PAIRED_BUILD.json')
m=runpy.run_path(str(old/'iteration-0597/layout.py'),run_name='verify')
report={}
for k in ('cgamex86.dll','uix86.dll','WolfSP.exe'):
    before=(earlier/k).read_bytes()
    after=(w/'paired/bin'/k).read_bytes()
    assert pin(before)==a['artifacts'][k]
    assert pin(after)=={k1:b['artifacts'][k][k1] for k1 in ('sha256','bytes')}
    sections,stamps=m['inspect'](before)
    assert m['inspect'](after)==(sections,stamps)
    fields=[(n,4)for n in stamps]
    if k=='WolfSP.exe':
        marker=b'----- R_Init -----\n\0'
        pos=before.index(marker)+len(marker)
        assert before.count(marker)==after.count(marker)==1 and pos==after.index(marker)+len(marker)
        assert b'__DATE__, __TIME__' in (w/'paired-lf/src/renderer/tr_init.c').read_bytes()
        for v in (before,after):assert re.fullmatch(rb'\d\d:\d\d:\d\d',v[pos:pos+8])
        fields.append((pos,8))
    clean=m['zeroed'](before,fields)
    assert m['zeroed'](after,fields)==clean
    diff=m['differences'](before,after)
    report[k]=dict(previous=pin(before),paired=pin(after),actual_differences=len(diff),locations=diff,
        verified_clock_fields=fields,equal_excluding_clocks=pin(clean))
    print(k,len(diff))
p=s/'CONSUMERS.json'
if not p.exists() and __name__!='verify':p.write_bytes((json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
assert read(p)==json.loads(json.dumps(report))
