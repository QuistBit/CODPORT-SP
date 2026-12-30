from pathlib import Path
import runpy,subprocess,hashlib,collections,json,re,sys
source=Path(__file__).parent
config=runpy.run_path(str(source/'prepare.py'),run_name='verify')
tools=runpy.run_path(str(source/'layout.py'),run_name='verify')
for k in ('w','source','git','prev','agg','lf','pin','base','store_record','stage','approved_targets','maps','recipes_by_target','header_sets','after','approved','before','game','natural','report'):
    if k!='source':globals()[k]=config[k]
release=w/'full'
obj=release/'obj'
inputs=(obj/'inputs').resolve()
receipt=dict(experiment='E0599',parent=base,source=report,abi=[85,61],protocol=61,tools={},targets={},artifacts={},comparison={},warnings=0,total_units=0)
for k in ('prepare.py','maps.py','full.cmd','maps.cmd','original.py','QUESTION.txt','layout.py','SET.json','ORIGINAL.json','ABI_GAME.txt','ABI_PAIR.txt','check.py','ledger.py','AUDIT.json'):
    data=lf((w/k).read_bytes())
    assert data.rstrip()==lf((source/k).read_bytes()).rstrip(),k
for k in ('abi.exe','pair.exe'):
    receipt['tools'][k]=pin((w.parent/'iteration-0458'/k).read_bytes())
    assert receipt['tools'][k]==approved['inputs'][k]
for k in ('ABI_GAME.txt','ABI_PAIR.txt'):assert (w/k).read_text('utf-8-sig').strip()==(game/k).read_text('utf-8-sig').strip()
layout={k.lower():v for k,v in after.items()}
header_names=set(h.lower() for group in header_sets.values() for h in group)
for name,defn in recipes_by_target.items():
    expected=approved_targets[name]
    seen={};groups={};count=0
    dep=obj/name/'dependencies'
    for i,c in enumerate(defn['compile']):
        for k in c['sources']:
            assert k.lower() not in groups
            groups[k.lower()]=c.get('headers')
    for f in dep.glob('*.json'):
        data=json.loads(f.read_bytes())['Data']
        compiled=Path(data['Source']).relative_to(inputs).as_posix().lower()
        chosen=groups.pop(compiled)
        mapping={k.lower():v.lower()for k,v in header_sets.get(chosen,{}).items()}
        count+=1
        for path in [data['Source']]+data['Includes']:
            f=Path(path)
            if not f.is_relative_to(inputs):continue
            local=f.relative_to(inputs).as_posix().lower()
            key=mapping.get(local,local)
            assert key in layout,(name,key)
            if key not in seen:
                assert pin((stage/key).read_bytes())==layout[key]
                if local not in header_names:assert pin(f.read_bytes())==layout[key],key
                seen[key]=layout[key]
    assert not groups and count==expected['tu']
    previous=maps[name]
    assert {k.lower()for k in previous}==set(seen),(name,sorted(set(seen)-{k.lower()for k in previous})[:5])
    for k,h in previous.items():
        raw=(game/'candidate-src'/k).read_bytes()
        assert pin(raw)==h and pin(lf(raw))==seen[k.lower()]
    log=b'\n'.join(k.read_bytes() for k in sorted((obj/name).glob('*.log')))
    assert not any(word in log for word in (b'C4013',b'C4098',b'error C',b'error LNK',b'error D'))
    issues=log.count(b'warning C')
    assert issues==expected['warnings'],(name,issues,expected['warnings'])
    receipt['targets'][name]=dict(tu=count,warnings=issues,input_count=len(seen),inputs=agg(seen),
        previous=expected['revision_aware_inputs'],log=pin(log),source_names_match=True,normalized_inputs_match=True)
    receipt['warnings']+=issues
    receipt['total_units']+=count
for k,v in approved['artifacts'].items():
    first=((game if k=='qagamex86.dll' else before)/'game-fields/bin'/k).read_bytes()
    actual=(release/'bin'/k).read_bytes()
    assert pin(first)==v
    receipt['artifacts'][k]=pin(actual)
    receipt['comparison'][k]=tools['compare'](w,first,actual,k)
assert receipt['total_units']==299
m=json.loads((w/'ORIGINAL.json').read_bytes())
assert m['descriptor']=={'6':['target',384],'7':['targetname',386]}
assert m['string_writes']==28 and m['lookups']==328 and len(m['conversions'])==8
assert len(m['refusal_before_script_error'])==4 and natural['failed']['field']=='target'
audit=runpy.run_path(str(source/'ledger.py'),run_name='verify')
receipt['audit']=pin((w/'AUDIT.json').read_bytes())
receipt['observed']=dict(rebuilt_units=299,raw_binary_identity=False,unclassified_differences=0,
    maps_checked=True,active_src_changed=False,new_live_attempt=False,
    string_writes=28,typed=8,controlled_errors=4,lookups=328,port_setter_pending=True)
path=w/'BUILD_INPUTS.json'
record=(json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode()
if source.resolve()==w.resolve() and not path.exists():
    with path.open('xb') as f:f.write(record)
assert path.read_bytes()==record
print(receipt['total_units'],receipt['warnings'],receipt['audit']['sha256'])
