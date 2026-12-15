from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0533')
items=[]
def extra(tag,script,watch,values,tail):
    items.append(dict(tag=tag,script=script,watch=watch,values=values,tail=tail,problem=''))
extra('read-once','a=[];a[0][1]=27;level.order=0;z=a[first()][last()];',['z','level.order'],[27,21],
      'first(){level.order=level.order*10+1;return 0;} last(){level.order=level.order*10+2;return 1;}')
for root in ('level.a','self.a','game["top"]'):
    call='self change()'if root=='self.a'else 'change()'
    extra('read-'+root,f'{root}=[];{root}[1]=12;old={root};v={root}[{call}];',
        ['v',root+'[1]','old[1]'],[4,4,12],'change(){'+root+'=[];'+root+'[1]=4;return 1;}')
if __name__=='__main__':
    exec((w/'original.py').read_text(encoding="utf-8-sig").split('\nrows=[]')[0])
    rows=[read_case(c)for c in items]
    data=(json.dumps(rows,indent=2)+'\n').encode()
    (w/'READ_ORDER.json').write_bytes(data)
    print(sha(data),[r['answers']for r in rows])
