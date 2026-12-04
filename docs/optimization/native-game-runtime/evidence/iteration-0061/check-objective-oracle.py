"""Bounded offline checks for the E0063 numeric log oracle; not GAME tests."""
import argparse
import importlib.util
import json
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--collector',type=Path,required=True)
p.add_argument('--real-log',type=Path,required=True)
a=p.parse_args()
spec=importlib.util.spec_from_file_location('e0063_objectives',a.collector)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
marker=b'[Campaign R47E] native map profile=training epoch=1\n'
compiled=b'[GSC R76] program compiled before BSP allocation epoch=1 id=1\n'
started=b'[GSC R77] started at game time 750ms\n'
prefix=marker+compiled+started
command=lambda n,slot,state: ('serverCommand: %d : cs %d "\\state\\%s"\n'%(n,slot,state)).encode()
passed=[]
def check(name,condition):
 if not condition: raise RuntimeError(name)
 passed.append(name)
def refuse(name,data):
 try: m.extract(data)
 except ValueError: passed.append(name)
 else: raise RuntimeError(name)
check('no_epoch_has_no_states',m.extract(b'other\n')['latest_state']==[None]*16)
check('unobserved_is_none',m.extract(prefix)['latest_state']==[None]*16)
refuse('latest_nontraining_refused',prefix+b'[Campaign R47E] native map profile=burnville epoch=2\n')
r=m.extract(prefix+command(7,1648,'3')+prefix)
check('repeated_epoch_number_discards_old_segment',r['latest_state'][1] is None and r['epoch']['ordinal']==2)
r=m.extract(prefix+command(7,1648,'4')+command(8,1648,'3')[:-1])
check('partial_final_line_not_completion',r['latest_state'][1]==4 and r['trailing_fragment_ignored_explicitly'])
refuse('invalid_numeric_state_refused',prefix+command(7,1648,'6'))
refuse('nonmonotonic_commands_refused',prefix+command(7,1648,'4')+command(6,1648,'3'))
refuse('missing_compiled_session_refused',marker+started+command(7,1648,'3'))
r=m.extract(a.real_log.read_bytes())
check('actual_final_done_then_current',r['objective_1_latest_done'] and r['latest_state'][2]==4 and r['events'][-2]['command']==766 and r['events'][-1]['command']==767)
print(json.dumps({'scope':'offline oracle checks, not GAME or full campaign regression','passed':passed,'count':len(passed),'failed':0},indent=2))
