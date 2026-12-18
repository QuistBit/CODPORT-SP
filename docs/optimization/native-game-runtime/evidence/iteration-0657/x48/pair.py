"""Join exactly two X48 observations to a validated X42 trace in the same log."""
from pathlib import Path
import hashlib,json,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'x42'))
from check import verify,need
keys='n h slot alloc sid actor k next sel task receipt status refs pins retired grant'.split()
def pair(data,digest):
 need(hashlib.sha256(data).hexdigest()==digest.lower(),'SHA256')
 lines=data.decode('utf-8','replace').splitlines()
 x=verify(lines,178)
 need(x['observed'],'X42 refused: '+str(x['reasons']))
 rows=[]
 for i,line in enumerate(lines):
  if '[X48]' not in line:continue
  fields=line.split('[X48]',1)[1].split()
  need(len(rows)<2 and len(fields)==len(keys),'X48 duplicate or incomplete')
  for k,v in zip(keys,fields):need(re.fullmatch(k+r'=-?\d+',v),'bad '+k)
  row={k:int(v.split('=')[1]) for k,v in zip(keys,fields)}
  sample=x['before' if not rows else 'after']
  need(all(row[k]==sample[k] for k in ('n','h','slot','alloc','actor')) and row['sid']==sample['session'],'X48 different sample')
  need(not row['grant'] and -6<=row['k']<=4,'unexpected grant or kind')
  for k in keys[7:]:need(0<=row[k]<2**64,'bad counter '+k)
  if row['k']<=0:need(not any(row[k] for k in keys[7:]),'unknown has data')
  elif row['k']==1:need(row['next'] and not any(row[k] for k in keys[8:]),'empty has owner')
  else:
   need(0<row['receipt']<row['next'] and row['task'] and row['refs'] and
        (row['sel']==0)==(row['k']==2) and row['status']<4 and row['retired']<2,'invalid owner')
  rows.append((i,row))
 need(len(rows)==2,'missing pair')
 start=next(i for i,s in enumerate(lines) if '[X42] start' in s)
 end=next(i for i,s in enumerate(lines) if '[X42] sample' in s)
 need(start<rows[0][0]<rows[1][0]<end,'out of X42 sample window')
 a,b=(r for _,r in rows)
 if min(a['k'],b['k'])<=0:result='unknown'
 elif a['k']==b['k']==1:result='empty_at_both'
 elif a['k']==b['k']==2 and (a['receipt'],a['task'])==(b['receipt'],b['task']):result='same_initial_holder'
 else:result='changed_or_other'
 if min(a['k'],b['k'])>0:need(b['next']>=a['next'],'receipt counter regressed')
 return dict(result=result,before=a,after=b,sha256=digest,grant=0)
if __name__=='__main__':
 try:out=pair(Path(sys.argv[1]).read_bytes(),sys.argv[2])
 except ValueError as exc:print(str(exc));sys.exit(2)
 print(json.dumps(out,indent=2))
 sys.exit(int(out['result']=='unknown'))
