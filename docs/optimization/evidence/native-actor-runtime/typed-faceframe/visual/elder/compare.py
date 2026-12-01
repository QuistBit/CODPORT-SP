"""Inspect observed first-goal handoffs; input rows keep line numbers from their original console log."""
from collections import Counter
import gzip
import json
from pathlib import Path
import re
import sys


def tick(line):
    return int(re.search(r'\btick=(\d+)',line)[1])


def summarize(lines):
    assert len(lines)>1 and all(a[0]<b[0] for a,b in zip(lines,lines[1:]))
    assert lines[0][1].startswith('[runner course goal] owner=223/1 ') and 'serial=3 step=1 node=117' in lines[0][1]
    assert 'got2carbine' in lines[-1][1]
    arrived=[row for row in lines if row[1].startswith('[Elder route] ') and 'arrived=1 notified=3' in row[1]]
    second=[row for row in lines if row[1].startswith('[runner course goal] ') and 'serial=4 step=2 node=118' in row[1]]
    handoff=[row for row in lines if row[1].startswith('[actor goal] ') and 'handoff=3->4' in row[1]]
    blocked=[row for row in lines if row[1].startswith('[472 blocked] ') and 'assignment=3 step=1' in row[1]]
    refused=Counter(re.search(r'line=(\d+) origin=([\d.,-]+) target=([\d.,-]+)',row[1]).groups() for row in blocked)
    unnotified=[row for row in lines if row[1].startswith('[Elder route] ') and 'blocked=1 arrived=0 notified=0' in row[1]]
    position=None
    if refused:
        (branch,xyz,goal),n=refused.most_common(1)[0]
        matches=[row for row in blocked if f'line={branch} origin={xyz} target={goal}' in row[1]]
        position={'n':n,'first':tick(matches[0][1]),'last':tick(matches[-1][1]),'line':int(branch),'xyz':xyz,
                  'target':goal}
    assert len(arrived)==len(handoff)==len(second) and len(second) in (0,1)
    if handoff:assert arrived[0][0]<second[0][0]<handoff[0][0]
    return {'first_goal_tick':tick(lines[0][1]),'arrived_notified_tick':tick(arrived[0][1]) if arrived else None,
            'second_goal_tick':tick(second[0][1]) if second else None,'accepted_handoff':bool(handoff),
            'most_frequent_refusal':position,'blocked_unnotified_rows':len(unnotified),
            'first_blocked_unnotified':unnotified[0][1] if unnotified else None}


def main(root):
    root=Path(root)
    result={}
    for name,receipt in json.loads((root/'sources.json').read_text()).items():
        with gzip.open(root/(name+'-first-goal.jsonl.gz'),'rt',encoding='utf8') as f:
            lines=list(map(json.loads,f))
        assert len(lines)==receipt['counts']
        result[name]=summarize(lines)
    assert result['typed-main']['accepted_handoff'] and result['faceframe-repeat']['accepted_handoff']
    assert not result['faceframe-full']['accepted_handoff']
    assert all(result[key]['blocked_unnotified_rows']>0 and not result[key]['accepted_handoff']
               for key in ['stage1-obstructed','stage4c-obstructed','faceframe-full'])
    assert result['stage1-obstructed']['most_frequent_refusal']['line']==1266
    assert result['faceframe-full']['most_frequent_refusal']['line']==1266
    assert json.loads((root/'summary.json').read_bytes())==result
    return result


if __name__=='__main__':
    values=main(Path(__file__).resolve().parent)
    for k,v in values.items():
        print(k, v['first_goal_tick'],v['arrived_notified_tick'],v['second_goal_tick'],v['most_frequent_refusal'])
