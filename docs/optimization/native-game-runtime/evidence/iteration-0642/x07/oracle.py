"""Read-only evidence oracle. No execution of the recorded probe scripts."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys


def load(root):
    docs={}
    for name,pin in json.loads(Path(__file__).with_name('inputs.json').read_bytes()).items():
        raw=(subprocess.check_output(['git','show',name]) if ':' in name
             else (root/'src'/name).read_bytes())
        if hashlib.sha256(raw).hexdigest()!=pin:
            raise ValueError(name)
        if name.endswith('.json'):
            docs[name.rsplit('/',1)[1]]=json.loads(raw)
    return docs


def request(cases,distance,walkdist,classifier,remaining,*,path,paired):
    """Match only the nonpaired, populated-path fixture at time 1000."""
    if path is not True or paired is not False:
        return None
    key=(distance,walkdist,classifier,remaining)
    matches=[r for r in cases if (r['distance'],r['walkdist'],r['classifier_input'],r['remaining_ms'])==key]
    if len(matches)!=1:
        return None
    return matches[0]['selected']


def publication(previous,requested,force):
    """Conditional prediction at 570D0 for a known, non-null request only."""
    if previous is None or requested is None or not requested or force not in (0,1):
        return None
    return 'enter_57080' if force or previous!=requested else 'same_source'


def check(d):
    if not __debug__:
        raise RuntimeError('Assertions required')
    game=d['ORIGINAL.json']['game']
    journey=d['RETAIL_PATH_OWNERS.json']
    assert game==d['PREFIX.json']['game']==d['REFERENCE.json']['game']==journey['original_game_sha256']
    exit9={r['label']:r for r in d['EXIT.json']}
    for label,flag,cell,top,ip in [('pop',0,13,0,'0x20065310'),('replace',1,0,1,'0x200575d0')]:
        case=exit9[label]
        first,second=case['calls']
        assert first['ip']=='0x20057610' and second['ip']==ip
        assert first['live'] and not second['live']
        assert (case['flags'],case['cell774'])==(flag,cell)
        assert case['after']==dict(queue=[],top=top)
    trav=journey['cases']['actual_traverse_pop_and_immediate_base_resume']
    assert trav['calls'].count('state_reducer')==2
    assert trav['calls'][-6:]==['apply_traverse_pop','traverse_exit','base_resume','base_think','look_update','finish']
    pop,=[r for r in d['REFERENCE.json']['cases'] if r['label']=='pop4']
    before,queued,last=pop['calls']
    assert queued['after']['queue']==[3,0] and queued['result']==1
    assert last['service']==[[2,7,4,0],[4,4,7,0]]
    assert last['stop']=='0x20065320' and last['result'] is None
    assert last['after']['actual']==[4] and last['after']['queue']==[]
    for tick in pop['calls']:
        r=tick['after']
        assert (r['current'],r['request'],r['thread'],r['force'],r['mode'])==('0x202dfaa0','0x0',12,0,4)
    same=d['ORIGINAL.json']['cases']
    assert len(same)==6
    for r in same:
        before=r['active_before']
        keep=r['producer']=='0x20057230'
        default=r['producer']=='0x20057550'
        assert keep or default or r['producer']=='0x20057580'
        category=before if keep else r['mode'] or (4 if default else 1)
        assert (category,int(not default))==(r['category'],r['class_byte'])
        reset=category==1 and before!=1
        assert r['history_cleared']==reset and r['actor_stores']==5+(category!=before)+21*reset
        assert publication('fixture','fixture',0)=='same_source'
    assert d['PREFIX.json']['until']=='0x20057080 excluded'
    changed,forced=d['PREFIX.json']['cases']
    for r,old,force,category in [(changed,0,0,6),(forced,'fixture',1,4)]:
        assert r['forced']==force and r['active']==r['pending']==category
        assert r['prior']==7 and r['mode_at_entry']==0
        assert publication(old,'fixture',force)=='enter_57080'
    assert publication(4,None,0) is None and publication(4,0,0) is None
    cases=d['selected.json']['cases']
    assert len(cases)==9 and d['selected.json']['now_ms']==1000
    for r in cases:
        far=r['distance']>=r['walkdist']
        assert r['compare_flag']==far
        choice='stop' if r['remaining_ms']==199 else 'walk' if not far or r['classifier_input']==2 else 'run'
        assert choice==request(cases,r['distance'],r['walkdist'],r['classifier_input'],r['remaining_ms'],
                               path=True,paired=False)
    for path,paired,classifier,ms in [(False,False,0,None),(None,False,0,None),(True,True,0,None),
                                       (True,False,None,None),(True,False,0,201)]:
        assert request(cases,90,16,classifier,ms,path=path,paired=paired) is None
    print('PASS: POP9 vs replacement, POP11 replay order, POP7 Think4 entry')
    print('PASS: 6 same-source publications, 2 pre-cleanup boundaries, 9 request cases, 7 unknown controls')
    print('slot 178 after POP9: unknown request, unknown publication')


if __name__=='__main__':
    check(load(Path(sys.argv[1])))
