"""Assign an explicit cause to each original M47 guard, preserving evaluation order."""
def refine(s,codes,once):
 def code(expr):
  i=max(max(codes)+1,600)
  codes[i]=expr
  return i
 s=once(s,'static int M47InFrame(int cursor){','int X42Identify(int);\nstatic int M47InFrame(int cursor){')
 for f in ('M47InFrame','M47Check'):
  a=s.index('    return ',s.index('static int '+f+'('))
  b=s.index(';',a)+1
  lines=[]
  for t in s[a+11:b-1].split('&&'):
   t=t.strip()
   assert t and t.count('(')==t.count(')')
   ret='0' if t.startswith(('M47InFrame(','M47Identify(')) else 'X42Identify(%d)'%code(f+' failed '+t)
   lines.append(f'    if(!({t}))return {ret};')
  s=s[:a]+'\n'.join(lines)+'\n    return 1;'+s[b:]
 s=once(s,'static int M47Slot(int cursor){','static int M47Slot(int cursor){\n    X42Identify(0);')
 s=once(s,'m47.phase=0; /* cancel a nested read','X42Identify(%d);m47.phase=0; /* cancel a nested read'%code('nested M47Slot'))
 s=once(s,'&& G_Cod1MapEntities() && M47Check(ent)','&& (G_Cod1MapEntities() || X42Identify(%d)) && M47Check(ent)'%code('pre map absent'))
 s=once(s,'!G_Cod1MapEntities() || memcmp(&before,&m47,sizeof(before)) || !M47Check(ent)',
     '!(G_Cod1MapEntities() || X42Identify(%d)) || (memcmp(&before,&m47,sizeof(before)) && !X42Identify(%d)) || !M47Check(ent)'%(code('post map absent'),code('turn changed')))
 a=s.index('static void G_RunFrameEntity(')
 b=s.index('\n}',a)
 part=s[a:b]
 routes=['expired event freed','free after event','not linked and never free','missile','spit','item/physics','alarm slave','alarm','mover/prop','client','record invalid','record visit','motion active','link invalid']
 returns=part.split('return;')
 assert len(returns)==len(routes)+1
 parts=[returns[0]]
 for reason,fragment in zip(routes,returns[1:]):
  parts.append('{X42_EXIT(%d);return;}'%code('route '+reason)+fragment)
 guard='#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n'
 return s[:a]+guard+'#define X42_EXIT(i) do {if(x42.active)x42.edge=(i);} while(0)\n#else\n#define X42_EXIT(i) ((void)0)\n#endif\n'+''.join(parts)+s[b:]
