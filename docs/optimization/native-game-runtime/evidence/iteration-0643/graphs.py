from graph import *
traces=[]
for flag in (0,1):
    for graph in ('empty','blocked','direct','bend'):
        for threshold in ([0.,2048.] if graph in ('direct','bend') else [0.]):
            key='%s-%d-%d'%(graph,flag,int(threshold))
            t=trial(key,flag=flag,graph=graph,threshold=threshold,stop_after='classify')
            print(key,phases(t)[-6:], [r['chain'] for r in hits(t,'build')],
                  [(r['path'],r['target'],r['far'])for r in hits(t,'locomotion')],flush=True)
            traces.append(t)
save(w/'GRAPHS.json',dict(game=h(raw),input=h(prior('ENTRY.json')),cases=traces))
