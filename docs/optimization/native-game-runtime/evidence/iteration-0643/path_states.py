from initialized import *
results=[]
for name,opts in [('native',{}),('unsupported',dict(support=False)),('zero',dict(trim=True)),('none',dict(initialize=False))]:
    for kind in ('direct','bend'):
        for threshold in (0.,2048.):
            key='%s-%s-%d'%(name,kind,int(threshold))
            t=trial(key,graph=kind,threshold=threshold,until=24949,**opts)
            print(key,phases(t)[-1],len(hits(t,'trace')),[r['op']for r in t['trace'] if r['op'].startswith('return_')],
                  [(r['result'],r['path'],r['until'])for r in hits(t,'classified')],
                  [(hex(r['request']),r['requested'])for r in hits(t,'selector')[1:]],t['stores'],flush=True)
            results.append(t)
save(w/'INITIALIZED.json',dict(game=h(raw),input=h(prior('ENTRY.json')),cases=results))
