"""Verify E0291 static lexical/parser paths, without executing original code."""
from pathlib import Path
import argparse,json,struct,hashlib,subprocess
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',required=True,type=Path);p.add_argument('--image',required=True,type=Path);a=p.parse_args();d=a.root/'docs/optimization/native-game-runtime';c=json.loads(Path(__file__).with_name('WAIT_SOURCE_ORDER.json').read_text());raw=a.image.read_bytes();assert sha(a.image)==c['original_ENGINE_image_sha256']
 assert subprocess.check_output(['git','rev-parse','HEAD:src'],cwd=a.root,text=True).strip()==c['active_src_tree']
 for row in c['ENGINE_spans']:
  lo=int(row['address'],16)-0x400000;hi=int(row['end_exclusive'],16)-0x400000;assert hashlib.sha256(raw[lo:hi]).hexdigest()==row['sha256']
 for row in c['tables']:
  lo=int(row['address'],16)-0x400000;assert hashlib.sha256(raw[lo:lo+row['bytes']]).hexdigest()==row['sha256']
 for row in c['source_pins']:assert sha(a.root/row['path'])==row['sha256']
 for row in c['reused']:assert sha(d/row['path'])==row['sha256']
 h=lambda at:struct.unpack_from('<h',raw,at-0x400000)[0];dw=lambda at:struct.unpack_from('<I',raw,at-0x400000)[0]
 # Start condition is pinned to the actual wrapper, not default INITIAL mode.
 assert dw(0x46d7af)==3 and 0x46d7b8+struct.unpack_from('<i',raw,0x6d7b4)[0]==0x46ae90
 tokens={row['fragment']:row for row in c['lexical_tokens']}
 for fragment,row in tokens.items():
  state=3;last=None;states=[]
  for pos,ch in enumerate((fragment+' ').encode()):
   if h(0x567600+state*2):last=(h(0x567600+state*2),pos)
   cl=raw[0x1677f0+ch*4]
   for _ in range(32):
    at=h(0x567cd8+state*2)+cl
    if h(0x568460+at*2)==state:break
    state=h(0x567ed8+state*2)
    if state>=245:cl=raw[0x167bf0+cl*4]
   else:raise AssertionError('Transition bound')
   state=h(0x5680d8+2*(h(0x567cd8+state*2)+cl));states.append(state)
   if h(0x567cd8+state*2)==395:break
  if h(0x567600+state*2):last=(h(0x567600+state*2),pos+1)
  assert last==(row['action'],len(fragment)) and states==row['states'] and hex(dw(0x46cdbc+last[0]*4))==row['action_target']
  site=int(row['return_site'],16)-0x400000;assert raw[site]==0xb8 and struct.unpack_from('<I',raw,site+1)[0]==row['external'] and raw[0x165d90+row['external']]==row['internal']
 def leaves(n):return [n['fragment']]if 'fragment'in n else sum((leaves(x)for x in n['children']),[])
 for witness in c['witnesses']:
  seq=[tokens[x]for x in witness['pieces']];states=[0];nodes=[];at=0;selected=[]
  for step in range(3000):
   st=states[-1];term=seq[at]['internal']if at<len(seq)else 0;base=h(0x566318+st*2);index=base+term
   act=h(0x566548+index*2)if base!=-32768 and 0<=index<=1066 and h(0x566da0+index*2)==term else -h(0x5660e8+st*2)
   if act==251:
    assert at>=len(seq)and step+1==witness['static_steps'];break
   if act>0:
    nodes.append(dict(symbol=term,fragment=seq[at]['fragment']if at<len(seq)else'<EOF>'));states.append(act);at+=1;continue
   assert act and act!=-32768;rule=-act;assert 1<=rule<=124
   count=h(0x565fe8+rule*2);lhs=h(0x565ee8+rule*2);children=nodes[-count:]if count else[]
   if count:del nodes[-count:];del states[-count:]
   node=dict(symbol=lhs,rule=rule,children=children)
   if rule in (82,84,111,112,115,116):selected.append(dict(rule=rule,lhs=lhs,rhs=[n['symbol']for n in children],lexical_leaves=leaves(node)))
   nodes.append(node);index=h(0x56645c+lhs*2)+states[-1];nxt=h(0x566548+index*2)if 0<=index<=1066 and h(0x566da0+index*2)==states[-1]else h(0x56622c+lhs*2);assert 0<=nxt<=250;states.append(nxt)
  else:raise AssertionError('Path bound')
  assert selected==witness['selected_reductions']
 # Native constructor/append dataflow is a pinned source proof, not an executed AST.
 print(json.dumps(dict(status='PASS_STATIC_LEXICAL_PARSER_CONTRACT',ENGINE_spans=len(c['ENGINE_spans']),tables=len(c['tables']),closed_functions=sum(x['closed_function']for x in c['ENGINE_spans']),static_paths=len(c['witnesses']),lexical_wait_order_qualified=True,native_execution=False,production_changed=False)))
if __name__=='__main__':main()
