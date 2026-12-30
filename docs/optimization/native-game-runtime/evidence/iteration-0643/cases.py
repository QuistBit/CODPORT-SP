from source import *
cases=[]
def run(label,**kw):
    t=trial(label,**kw)
    seq=phases(t)
    print(label,seq.count('dispatch'),[x['flag'] for x in hits(t,'range')],seq[seq.index('claim')+1:],flush=True)
    cases.append(t)
for flag in (0,1):
    for name,args in [
      ('boundary',dict(stop_after='nearest')),
      ('no-start',dict()),
      ('no-goal',dict(lookup='start')),
      ('solver',dict(lookup='both')),
      ('early',dict(goals=(1,))),
      ('reverse',dict(goals=(2,1))),
      ('coincident',dict(goals=(0,))),
      ('repeat',dict(goals=(1,2,2))),
      ('delay',dict(delay=True)),
      ('occupied',dict(blocked=True)),
      ('precleared',dict(initial=False)),
      ('dead',dict(alive=0)),
      ('inactive',dict(active=0)),
      ('unheld',dict(handle=0,alive=0)),
      ('other',dict(team=2,slot=213))]:
        run(name+'-'+str(flag),flag=flag,**args)
save(w/'CASES.json',dict(game=h(raw),input=h(prior('ENTRY.json')),cases=cases))
