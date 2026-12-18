"""Verify one Pathfinder X42 trace. 0 observed, 1 refused, 2 incomplete/inconsistent."""
import argparse,hashlib,json,re
from pathlib import Path
CODES={int(k):v for k,v in json.loads(Path(__file__).with_name('reasons.json').read_text('utf-8-sig')).items()}
FIELDS={'start':'slot p h f epoch session grant',
 'sample':'slot n rc phase check miss event p h f epoch alloc session early program runtime catalog actor identity controller aux init tree record',
 'route':'slot outer edge prior entry entered record motion link terminal passed role ai openP openH openF grant',
 'finish':'slot p h f visits inuse grant'}
SEAL=FIELDS['sample'].split()[7:]
def need(ok,msg):
 if not ok:raise ValueError(msg)
def verify(lines,slot=178,expected=None):
 rows=[];m48=[]
 for i,line in enumerate(lines,1):
  if '[M48]' in line:
   fields=dict(re.findall(r'\b(\w+)=(-?\d+)\b',line.split('[M48]',1)[1]))
   if fields.get('slot')==str(slot):m48.append((i,{k:int(v) for k,v in fields.items()}))
  if '[X42]' not in line:continue
  t=line.split('[X42]',1)[1].split()
  need(t and t[0] in FIELDS,f'unknown phase at line {i}')
  fields=FIELDS[t[0]].split()
  need(len(t)==1+len(fields),f'incomplete {t[0]} at line {i}')
  data={}
  for k,v in zip(fields,t[1:]):
   need(re.fullmatch(k+r'=-?\d+',v),f'bad {k} at line {i}')
   data[k]=int(v.split('=')[1])
  need(data['slot']==slot and not data.get('grant'),f'wrong scope at line {i}')
  rows.append((t[0],data,i))
 need(rows and rows[0][0]=='start','missing R77')
 a=rows[0][1]
 out=dict(start=a,observed=False,grant=0,reasons=[])
 fail=out['reasons'].append
 if not a['session'] or not a['epoch']:
  need(len(rows)==1,'unexpected samples for absent R77')
  fail('R77 session or epoch absent')
  return out
 need(rows[-1][0]=='finish','missing end of entity traversal')
 end=rows[-1][1]
 need(all(a[k]==end[k] for k in ('p','h','f')),'frame changed')
 need(end['inuse'] in (-1,0,1),'bad inuse')
 if expected is not None and a['h']!=expected:fail('different start time')
 if not (0<=a['p']<a['h']<=0xffffff and a['h']-a['p']==50):fail('invalid opening interval')
 out['finish']=end
 if not end['visits']:
  need(len(rows)==2,'data without owner visit')
  fail({-1:'cursor never reached slot',0:'slot unused',1:'no owner callback'}[end['inuse']])
  return out
 need(end['visits']==1,'duplicate owner visit')
 need([n for n,_,_ in rows]==['start','sample','sample','route','finish'],'duplicate or missing phase')
 b,c,r=[row[1] for row in rows[1:4]]
 need([b['n'],c['n']]==[0,1],'sample order')
 out.update(before=b,after=c,route=r)
 need(r['role'] in (0,1,2) and r['terminal'] in (0,1),'invalid route')
 def report(key,v,lo,hi):
  need(lo<=v<hi and v in CODES,f'unknown reason {v}')
  fail(f'{key} {v} {CODES[v]}')
 if r['edge']:report('exit',r['edge'],624,638)
 if r['entry']!=1 and r['prior']:report('entry',r['prior'],400,624)
 if r['ai']!=1:fail('g_ai')
 if r['entry']!=1 or r['entered']!=2:fail('no M47Enter')
 if not r['terminal']:fail('not terminal')
 if (r['record'],r['motion'],r['link'])!=(0,0,1):fail('record, motion or link')
 if [r[k] for k in ('openP','openH','openF')]!=[a[k] for k in ('p','h','f')]:fail('opening changed')
 same=all(x['rc']==1 for x in (b,c))
 for x,label in ((b,'pre'),(c,'post')):
  if not x['rc']:fail(label+' not sampled')
  elif x['rc']!=1:report(label,-x['rc'],1,400)
  else:
   if not all(x[k]==a[k] for k in ('p','h','f','epoch','session')):fail(label+' R77 mismatch')
   if not all(x[k]>0 for k in ('alloc','program','runtime','catalog','actor','identity','init','tree','record')):fail(label+' missing identity')
  if x['check']!=1 or x['phase']!=2 or x['miss']:
   fail(label+' M49 check')
   if x['miss']:report(label+' M47',x['miss'],400,624)
  if label=='post' and x['rc'] and x['event']!=-1:fail(label+' script event')
 out['differences']={k:[b[k],c[k]] for k in SEAL if b[k]!=c[k]}
 out['seal_equal']=not out['differences'] if same else None
 if out['differences']:fail('observed fields changed')
 if r['passed']!=1:fail('ScriptRun not confirmed')
 relevant=[(i,x) for i,x in m48 if rows[0][2]<i<rows[-1][2] and x.get('t')==a['h']]
 if r['role']:
  need(len(relevant)==1 and relevant[0][0]<rows[1][2],'missing, duplicate or late M48')
  m=relevant[0][1]
  need(m.get('grant')==0 and m.get('role')==r['role'] and m.get('outer')==r['outer'],'M48 scope')
  need(r['role']==(1 if r['outer']==slot else 2),'outer/subject mismatch')
  if same:need(m.get('serial')==b['actor'],'M48 owner')
  need(m.get('valid') in (0,1) and 'status' in m,'M48 result missing')
  out.update(m48_status=m['status'],m48_valid=m['valid'])
 else:
  need(not relevant,'unexpected M48')
  fail('M47Take not confirmed')
 out['observed']=not out['reasons']
 return out
def main():
 p=argparse.ArgumentParser()
 p.add_argument('log',type=Path)
 p.add_argument('--slot',type=int,default=178)
 p.add_argument('--expected',type=int)
 p.add_argument('--sha256')
 args=p.parse_args()
 data=args.log.read_bytes()
 digest=hashlib.sha256(data).hexdigest()
 try:
  need(not args.sha256 or args.sha256.lower()==digest,'SHA256 mismatch')
  result=verify(data.decode('utf-8','replace').splitlines(),args.slot,args.expected)
 except ValueError as ex:
  print(json.dumps(dict(sha256=digest,incomplete=str(ex))))
  return 2
 print(json.dumps(dict(sha256=digest,**result),indent=2))
 return 0 if result['observed'] else 1
if __name__=='__main__':raise SystemExit(main())
