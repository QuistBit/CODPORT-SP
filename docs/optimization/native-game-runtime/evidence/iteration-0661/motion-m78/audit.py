"""M78 read-only source audit. Run from worktree, pass iteration-0660 and optional E0598 log."""
import contextlib, hashlib, io, json, re, runpy, sys
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")
root = Path(sys.argv[1])
work = Path(__file__).resolve().parent.parent
with contextlib.redirect_stdout(io.StringIO()):
    checked = runpy.run_path(str(work/'motion-m74'/'audit.py'))
m = checked['m']
git, sha = m['git'], m['sha']
parent = checked['parent']
edits = {k:v for k,v in checked['overlay'].items() if k.startswith('src/')}
assert edits.keys().isdisjoint(checked['after'])
edits.update(checked['after'])
projection = m['tree'](parent,'src',edits)


both = m['patch'](331,'prone-command.patch')+m['patch'](334,'course-retirement.patch')
natural = m['edit']({p:git('show',parent+':'+p) for p in set(p for p,_,_ in both)},both)
assert projection==m['tree'](parent,'src',natural)=='5ce825f4a3a0d8ca2055551ee51560e830866e92'


def receipt(n):
    return json.loads((root/n).read_text(encoding='utf-8-sig'))


hist = json.loads(m['evidence'](335,'NATURAL_TRAINING_RECEIPT.json'))
prior = json.loads(m['evidence'](334,'COURSE_RETIREMENT.json'))
arm = hist['arms']['e0330-full-route']
base = arm['source_parent']
assert git('rev-parse',base+':src').decode().strip()==hist['source']==prior['production_src_tree']
assert sha(m['evidence'](334,'course-retirement.patch'))==prior['unapplied_patch_sha256']
delta = set(git('diff','--name-only',base,parent,'--','src').decode().splitlines())
delta.update(edits)
assert all(k.startswith('src/game/gsc_host/') or k in ('src/qcommon/cod1_actor_aim_weight14.h','src/game/g_cod1_entity_host.h')
           for k in delta)
pair = receipt('candidate/PAIR.json')
assert pair['production_src_tree']==git('rev-parse',parent+':src').decode().strip()
assert pair['candidate']==receipt('candidate/ENTRY.json')['src']==checked['change']['src_tree']
assert pair['trial']=='e0662-ordinary-candidate'
assert pair['observer_abi']['status']==0
matched = sorted(k for k,v in arm['raw_modules'].items() if pair['artifacts'][k]==v)
assert matched==['WolfSP.exe','cgamex86.dll','uix86.dll']
assert pair['settings']['cg_e0330Route']==pair['settings']['ui_e0337ClickPregame']=='1'
assert receipt('candidate/controls/inputs.json')==pair['controls']
drivers = pair['controls']['generated']
for k,v in drivers.items():
    assert sha((root/'candidate/controls'/k).read_bytes())==v
assert 'advance_range.py' not in drivers
advance = root.parent/'iteration-0335/advance_range.py'
assert sha(advance.read_bytes())=='5a19a07e7507e7563041cd41b63111f5a08256ae8055b5008f581ecad4677d0f'
route = m['evidence'](335,'cg_e0330_route.inc')
assert all(t in route for t in (b'+attack',b'+cod1adstoggle',b'command.weapon',b'[E0337 INVENTORY]'))
assert not any(t in route for t in (b'STAT_COD1_ADS',b'command.buttons',b'command.wbuttons'))
out = dict(projected_src=projection, changes_from_ordinary_0337=sorted(delta),
           matched_0662_receipt=matched, generated=sorted(drivers))
if len(sys.argv)>2:
    data = Path(sys.argv[2]).read_bytes()
    assert sha(data)=='bb05966b05d00ce7960bdfb3c38d0d7bc9d8c1db1fb4589cb41f931e3b875e8a'
    lines = data.decode('utf8',errors='replace').splitlines()
    def row(tag,seq):
        hits = [l for l in lines if l.startswith(tag+' seq='+str(seq)+' ')]
        assert len(hits)==1
        return dict(re.findall(r'(\w+)=([^ ]+)',hits[0]))
    def probe(seq,kind='sample'):
        r,w,i = [row(tag+'] '+kind,seq) for tag in ('[E0330 ROUTE','[E0335 PLAYER','[E0337 INVENTORY')]
        assert r['snap']==w['snap']==i['snap']
        assert i['selected']==i['predicted']==i['command']==w['weapon']=='36'
        return [int(x) for x in (r['time'],r['cmd'],w['state'],w['clip'],w['reserve'])]
    for seq,key in ((921,'M'),(924,'X')):
        p = row('[E0330 ROUTE] press',seq)
        q = probe(seq,'release')
        assert p['button']==key and q[0]-int(p['time'])>=int(p['duration'])
        out[key]=[int(p['time']),q,probe(seq+1),probe(seq+2)]
    press,release,spent,ready=out['X']
    assert release[1]<press<spent[1]<release[0]<ready[1]
    assert release[3:]==[15,165] and spent[3:]==ready[3:]==[14,165] and ready[2]==0
print(json.dumps(out,indent=2))
